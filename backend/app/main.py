import os
import threading
import time
import uuid
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.agents.orchestrator import run_verification
from app.database.store import (
    create_user,
    database_connected,
    database_mode,
    delete_report,
    get_report,
    get_user_by_email,
    list_reports,
    save_report,
    utc_now,
)
from app.models.schemas import ContentRequest, LoginRequest, RegisterRequest, UrlRequest
from app.security import create_token, current_user, hash_password, verify_password

load_dotenv()

app = FastAPI(
    title="Verity AI Content Verification API",
    description="Evidence-aware, multi-agent content and URL review. Results are not a guarantee of truth or safety.",
    version="1.0.0",
)

origins = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

_limits: dict[str, deque[float]] = defaultdict(deque)
_limit_lock = threading.Lock()


@app.middleware("http")
async def request_limits(request: Request, call_next):
    if request.url.path.startswith("/api/"):
        client = request.client.host if request.client else "unknown"
        analyzing = request.url.path in ("/api/analyze/content", "/api/analyze/url")
        key = f"{client}:analysis" if analyzing else client
        now = time.monotonic()
        with _limit_lock:
            requests = _limits[key]
            while requests and requests[0] < now - 60:
                requests.popleft()
            limit = 10 if analyzing else 60
            if len(requests) >= limit:
                return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded. Please wait a minute and try again."})
            requests.append(now)
            if len(_limits) > 5000:
                expired = [item for item, timestamps in _limits.items() if not timestamps or timestamps[-1] < now - 60]
                for item in expired:
                    _limits.pop(item, None)
    if request.headers.get("content-length") and int(request.headers["content-length"]) > 20_000:
        return JSONResponse(status_code=413, content={"detail": "Request body is too large"})
    return await call_next(request)


def _session_response(user: dict) -> dict:
    return {
        "access_token": create_token(user["id"]),
        "token_type": "bearer",
        "user": {"id": user["id"], "name": user["name"], "email": user["email"]},
    }


@app.get("/api/health")
def health():
    mode = database_mode()
    connected = database_connected() if mode == "mongodb" else False
    return {
        "status": "ok" if mode == "in-memory demo" or connected else "degraded",
        "database": mode,
        "database_connected": connected,
        "demo_mode": mode == "in-memory demo",
    }


@app.post("/api/auth/register")
def register(payload: RegisterRequest):
    user = {
        "id": str(uuid.uuid4()),
        "email": payload.email,
        "name": payload.name,
        "password_hash": hash_password(payload.password),
        "created_at": utc_now().isoformat(),
    }
    if not create_user(user):
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    return _session_response(user)


@app.post("/api/auth/login")
def login(payload: LoginRequest):
    user = get_user_by_email(payload.email)
    if not user or not verify_password(payload.password, user.get("password_hash", "")):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    return _session_response(user)


def _run_and_save(value: str, input_type: str, user: dict) -> dict:
    try:
        result = run_verification(value, input_type)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    report_id = str(uuid.uuid4())
    created = datetime.now(timezone.utc).isoformat()
    logs = [{
        "report_id": report_id,
        "user_id": user["id"],
        "agent": finding["agent"],
        "status": finding.get("status", "complete"),
        "created_at": created,
    } for finding in result["findings"]]
    report = {
        "id": report_id,
        "user_id": user["id"],
        "input": value,
        "type": input_type,
        "created_at": created,
        **result,
        "agent_logs": logs,
    }
    save_report(report)
    return {key: value for key, value in report.items() if key not in ("user_id", "agent_logs")}


@app.post("/api/analyze/content")
def analyze_content(payload: ContentRequest, user: dict = Depends(current_user)):
    return _run_and_save(payload.content.strip(), "content", user)


@app.post("/api/analyze/url")
def analyze_url(payload: UrlRequest, user: dict = Depends(current_user)):
    return _run_and_save(payload.url.strip(), "url", user)


@app.get("/api/verification/history")
def verification_history(user: dict = Depends(current_user)):
    reports = list_reports(user["id"])
    return [{key: value for key, value in report.items() if key not in ("user_id", "agent_logs")} for report in reports]


@app.get("/api/verification/{report_id}")
def verification_report(report_id: str, user: dict = Depends(current_user)):
    report = get_report(report_id, user["id"])
    if not report:
        raise HTTPException(status_code=404, detail="Verification report not found")
    return {key: value for key, value in report.items() if key not in ("user_id", "agent_logs")}


@app.delete("/api/verification/{report_id}", status_code=204)
def remove_verification(report_id: str, user: dict = Depends(current_user)):
    if not delete_report(report_id, user["id"]):
        raise HTTPException(status_code=404, detail="Verification report not found")
    return None


@app.get("/api/agents/status")
def agent_status(user: dict = Depends(current_user)):
    del user
    return {
        "orchestrator": "ready",
        "demo_mode": not bool(
            os.getenv("GOOGLE_SAFE_BROWSING_API_KEY", "").strip()
            or os.getenv("GOOGLE_FACT_CHECK_API_KEY", "").strip()
            or (
                os.getenv("ENABLE_LLM_ANALYSIS", "false").lower() == "true"
                and os.getenv("OPENAI_API_KEY", "").strip()
            )
        ),
        "agents": [
            {"name": name, "description": description, "status": "ready"}
            for name, description in [
                ("Content Analysis Agent", "Extracts claims and flags suspicious language."),
                ("URL Analysis Agent", "Inspects URL syntax and optional reputation signals; never visits the submitted site."),
                ("Phishing Detection Agent", "Looks for credential, impersonation, and payment-pressure cues."),
                ("Fact-Checking Agent", "Uses an optional fact-check source; otherwise leaves claims unverified."),
                ("Risk Assessment Agent", "Combines indicators while preserving uncertainty."),
                ("Report Generation Agent", "Returns findings, evidence status, and safer next steps."),
            ]
        ],
    }


@app.get("/api/dashboard/stats")
def dashboard_stats(user: dict = Depends(current_user)):
    reports = list_reports(user["id"])
    counts = {"total": len(reports), "high_risk": 0, "medium_risk": 0, "low_risk": 0, "needs_evidence": 0}
    for report in reports:
        risk = report.get("risk_level", "")
        key = {
            "HIGH_RISK": "high_risk",
            "MEDIUM_RISK": "medium_risk",
            "LOW_RISK": "low_risk",
            "NEEDS_MORE_EVIDENCE": "needs_evidence",
        }.get(risk)
        if key:
            counts[key] += 1
    now = datetime.now(timezone.utc).date()
    chart = []
    for offset in range(6, -1, -1):
        day = now - timedelta(days=offset)
        chart.append({
            "day": day.strftime("%a"),
            "count": sum(1 for report in reports if str(report.get("created_at", "")).startswith(day.isoformat())),
        })
    recent = [{key: value for key, value in report.items() if key not in ("user_id", "agent_logs", "findings", "evidence", "next_steps", "explanation")} for report in reports[:5]]
    return {**counts, "chart": chart, "recent": recent, "database": database_mode()}
