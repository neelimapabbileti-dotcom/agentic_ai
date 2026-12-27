import os
import threading
from datetime import datetime, timezone
from typing import Any

from dotenv import load_dotenv
from pathlib import Path
from pymongo.errors import DuplicateKeyError, PyMongoError

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(ENV_FILE)

_lock = threading.RLock()
_memory = {"users": {}, "verification_history": {}, "reports": {}, "agent_logs": []}
_mongo = None
_database = None

mongo_url = os.getenv("MONGO_URL", "").strip()
if mongo_url:
    from pymongo import MongoClient

    _mongo = MongoClient(
        mongo_url,
        serverSelectionTimeoutMS=5000,
        connectTimeoutMS=5000,
        appname="VerityAI",
    )
    try:
        _mongo.admin.command("ping")
    except PyMongoError as exc:
        _mongo.close()
        raise RuntimeError(
            "MONGO_URL is configured, but MongoDB could not be reached. "
            "Check the connection string, network access, and database credentials."
        ) from exc

    database_name = os.getenv("MONGO_DATABASE", "verity").strip()
    if not database_name:
        _mongo.close()
        raise RuntimeError("MONGO_DATABASE must not be empty")
    _database = _mongo[database_name]
    _database.users.create_index("email", unique=True)
    _database.verification_history.create_index([("user_id", 1), ("created_at", -1)])
    _database.reports.create_index([("user_id", 1), ("created_at", -1)])
    _database.agent_logs.create_index([("report_id", 1), ("created_at", -1)])


def database_mode() -> str:
    return "mongodb" if _database is not None else "in-memory demo"


def database_connected() -> bool:
    if _database is None:
        return False
    try:
        _mongo.admin.command("ping")
        return True
    except PyMongoError:
        return False


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _collection(name: str):
    return _database[name] if _database is not None else None


def get_user_by_email(email: str) -> dict[str, Any] | None:
    with _lock:
        if _database is not None:
            return _collection("users").find_one({"email": email}, {"_id": 0})
        return _memory["users"].get(email)


def create_user(user: dict[str, Any]) -> bool:
    with _lock:
        if _database is not None:
            try:
                _collection("users").insert_one({**user, "_id": user["id"]})
            except DuplicateKeyError:
                return False
            return True
        if user["email"] in _memory["users"]:
            return False
        _memory["users"][user["email"]] = user
        return True


def save_report(report: dict[str, Any]) -> None:
    with _lock:
        if _database is not None:
            doc = {**report, "_id": report["id"]}
            _collection("reports").insert_one(doc)
            _collection("verification_history").insert_one(doc)
            for entry in report.get("agent_logs", []):
                _collection("agent_logs").insert_one({**entry, "_id": f'{report["id"]}:{entry["agent"]}'})
            return
        _memory["reports"][report["id"]] = report
        _memory["verification_history"][report["id"]] = report
        _memory["agent_logs"].extend(report.get("agent_logs", []))


def get_report(report_id: str, user_id: str) -> dict[str, Any] | None:
    with _lock:
        if _database is not None:
            return _collection("reports").find_one({"_id": report_id, "user_id": user_id}, {"_id": 0})
        report = _memory["reports"].get(report_id)
        return report if report and report["user_id"] == user_id else None


def list_reports(user_id: str, limit: int = 100) -> list[dict[str, Any]]:
    with _lock:
        if _database is not None:
            docs = _collection("verification_history").find({"user_id": user_id}, {"_id": 0}).sort("created_at", -1).limit(limit)
            return list(docs)
        docs = [r for r in _memory["verification_history"].values() if r["user_id"] == user_id]
        return sorted(docs, key=lambda report: report["created_at"], reverse=True)[:limit]


def delete_report(report_id: str, user_id: str) -> bool:
    with _lock:
        if _database is not None:
            query = {"_id": report_id, "user_id": user_id}
            result = _collection("reports").delete_one(query)
            _collection("verification_history").delete_one(query)
            _collection("agent_logs").delete_many({"report_id": report_id, "user_id": user_id})
            return result.deleted_count == 1
        report = _memory["reports"].get(report_id)
        if not report or report["user_id"] != user_id:
            return False
        del _memory["reports"][report_id]
        _memory["verification_history"].pop(report_id, None)
        _memory["agent_logs"] = [row for row in _memory["agent_logs"] if row.get("report_id") != report_id]
        return True
