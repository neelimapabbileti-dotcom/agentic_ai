# Agentic AI Powered Digital Content Verification

 Agentic AI Powered Digital Content Verification is a responsive React + FastAPI demo of an evidence-aware content and URL review workflow. It coordinates specialist agents and stores private reports. It is decision support only: it cannot guarantee truth or safety.

## What works in the starter

- Landing page, registration/sign-in, dashboard, content and URL checks, agent architecture, reports, history, and project overview.
- Password hashing and signed, expiring bearer tokens.
- Per-account report access and deletion.
- LangGraph orchestration of six specialist reviews.
- Heuristic content/phishing checks and URL parsing that **does not open or crawl submitted websites**.
- Optional Google Safe Browsing, Google Fact Check Tools, and OpenAI-compatible content analysis, all called only when explicitly configured.
- MongoDB persistence when configured; otherwise an explicitly labelled in-memory demo store (data is lost when the API process stops).
- Request rate limits, payload limits, CORS allow-list, and password/input validation.

Fact-check references are shown only when the configured fact-check service returns them. A related fact-check article is not automatically a verdict on user input. Confidence is left blank because this implementation has no calibrated confidence model. A “low risk” result is not proof of safety.

## Project layout

```text
frontend/
  src/App.jsx                 React pages, navigation, and report views
  src/services/api.js         Axios API client
  src/styles.css              Responsive dark SaaS UI
backend/
  app/main.py                 FastAPI endpoints and request limits
  app/security.py             Password hashing and bearer tokens
  app/database/store.py       MongoDB / in-memory storage adapter
  app/agents/                 Six agents and LangGraph orchestrator
  .env.example                Safe configuration template
```

## Prerequisites

- Python 3.10+ (the project is developed for Python 3.12)
- Node.js 18+ and npm
- MongoDB Community locally or a MongoDB Atlas connection string (optional for trying the demo)
- VS Code with the Python and JavaScript/TypeScript extensions (recommended)

## Run it in VS Code on Windows

Open the project folder in VS Code. Use **Terminal → New Terminal** and run these steps in separate terminals so both servers remain running.

### 1. Start the FastAPI backend

```powershell
cd backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `backend/.env` and set `APP_SECRET` to a long, random value. For example, generate one with:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Paste the printed value into `.env`; do not commit `.env` or share your provider keys. To persist data, set `MONGO_URL` to your local or Atlas URI and `MONGO_DATABASE=verity`. The backend pings MongoDB before it starts and creates indexes for the `users`, `verification_history`, `reports`, and `agent_logs` collections. When `MONGO_URL` is configured but cannot be reached, startup fails with a connection error instead of silently falling back to temporary storage.

Run the API from the `backend` directory:

```powershell
uvicorn app.main:app --reload
```

Open `http://localhost:8000/docs` for the interactive API and `http://localhost:8000/api/health` to see the database mode.

### 2. Start the React frontend

In another VS Code terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite, normally `http://localhost:5173`. Axios calls the API at `http://localhost:8000/api` by default. To use a different backend, create `frontend/.env` with:

```text
VITE_API_URL=http://localhost:8000/api
```

Restart Vite after changing environment variables. Set `CORS_ORIGINS` in the backend `.env` to the exact frontend origin if it differs from `http://localhost:5173`.

## Optional live providers

The app remains in demo mode when these are unconfigured. Configure provider keys in **backend/.env only**:

- `GOOGLE_SAFE_BROWSING_API_KEY`: submits the URL string to Google's Safe Browsing API. The target URL itself is never fetched by this application.
- `GOOGLE_FACT_CHECK_API_KEY`: queries Google Fact Check Tools for related public claim reviews.
- `ENABLE_LLM_ANALYSIS=true` plus `OPENAI_API_KEY` and optionally `OPENAI_MODEL`: sends submitted content to the configured OpenAI API for an additional language observation. This is not a fact check and is not independent evidence. Do not enable it for sensitive text.

Review the providers' terms and privacy practices before enabling them. Provider errors are not presented as a clean/safe result.

## Connect FastAPI to MongoDB

1. Start MongoDB locally, or create an Atlas cluster and database user.
2. Put the URI in `backend/.env` as `MONGO_URL=...`. A local URI looks like `mongodb://127.0.0.1:27017`; Atlas gives you a `mongodb+srv://...` URI in **Connect → Drivers**. For Atlas, allow your development IP in Network Access, use a least-privilege database user, and URL-encode special characters in the password.
3. Keep the URI out of the frontend and source control.
4. Restart Uvicorn; `/api/health` should report `"database": "mongodb"` and `"database_connected": true`.
5. Registration creates a user document; a verification creates report/history documents and agent activity records.

The fallback memory store is for local evaluation, not multi-worker deployment. For production, configure MongoDB, a strong secret, TLS, a proper identity/session policy, and a shared rate-limit backend.

## Verify the features

1. Create an account and sign in. Passwords are stored as PBKDF2 hashes, not plaintext.
2. On the dashboard choose **New verification**, paste sample text, and submit. The report shows the four-outcome risk scale, agent findings, evidence status, and safe next steps.
3. Choose **Check a URL**. URL parsing is performed locally; without Safe Browsing configured the report says it is demo/heuristic. The application does not request the submitted URL.
4. Visit **AI agents** to see the architecture and **History** to reopen/delete your own reports.
5. Create a second account and confirm that it cannot open the first account's report (the API returns 404).
6. Use `/docs` to inspect endpoints: `/api/auth/register`, `/api/auth/login`, `/api/analyze/content`, `/api/analyze/url`, `/api/verification/history`, `/api/verification/{report_id}`, `/api/agents/status`, and `/api/dashboard/stats`.
7. Check `http://localhost:8000/api/health` to see whether demo memory or MongoDB is active.

Build the production frontend with `npm run build` in `frontend/`.

## Troubleshooting

- **PowerShell blocks activation:** use `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate the virtual environment again. Alternatively run `.venv\Scripts\python.exe -m pip install -r requirements.txt` without activation.
- **Frontend cannot connect:** confirm Uvicorn is running on port 8000, Vite on 5173, and `CORS_ORIGINS` includes the browser origin.
- **MongoDB connection error:** verify the URI, Atlas network allow-list, database user, and outbound network access. Blank `MONGO_URL` is valid for demo mode.
- **External provider unavailable:** reports retain uncertainty and explain the evidence gap; check the key, provider quota, and API access.
- **Vite package script issue in PowerShell:** use `npm.cmd install` and `npm.cmd run dev` if execution policy blocks `npm.ps1`.
- **API docs:** inspect the response details at `http://localhost:8000/docs`; validation errors, unauthorized access, rate limits, and provider configuration errors are reported explicitly.

## Important limitations

The built-in content and phishing agents use transparent phrase-pattern heuristics; they do not prove content false or identify every scam. Fact-check lookup returns related reviews, not a definitive classification. The optional language model can be wrong and receives user text when enabled. No confidence score is shown because no calibrated model supports one. Never rely on this demo for emergencies, financial decisions, or sensitive account security.

Scikit-learn is present in the backend environment, but no classifier is enabled: a trustworthy model requires a representative, labeled dataset and validation process, neither of which is supplied here. The app does not train on invented examples or imply that a heuristic is a validated machine-learning result.
