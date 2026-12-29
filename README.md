# OneClick AI — Chrome Extension for Browser Automation

A web-first browser workflow recorder and local Playwright replayer. Record your navigation and clicks once with the Chrome extension, compile them into a clean JSON workflow, and replay them with one click from the dashboard.

## ✨ Features

- **Chrome Extension (Manifest V3)**: Records navigation events, accessible button/link clicks, and safe field metadata directly in the browser.
- **FastAPI Backend**: Compiles recorded events into a versioned JSON workflow DSL (`OWD v1`), stores workflows and execution history in SQLite (or PostgreSQL via `DATABASE_URL`).
- **Local Playwright Runner**: Replays saved workflows in Chromium with automatic element visibility waiting, exact-first matching with safe unique partial-match fallback, and post-click load guards.
- **Next.js Dashboard**: View saved workflows, inspect replayable steps, refresh the list, and trigger local replay runs.
- **Safety & Privacy by Design**:
  - Passwords, OTPs, and typed input values are **never** recorded.
  - Consecutive duplicate navigations are automatically deduplicated on compile.
  - URL validation blocks non-HTTP(S) schemes, embedded credentials, `localhost`, `.local`, and private/reserved IP addresses.
  - Supports an optional `ALLOWED_REPLAY_HOSTS` allowlist.

## 🏗️ Architecture

```text
oneclick-ai/
├── backend/              # FastAPI REST API, SQLAlchemy models, compiler & Playwright runner
│   ├── app/
│   │   ├── core/         # Pydantic settings / environment config
│   │   ├── db/           # SQLAlchemy engine & session management
│   │   ├── services/     # Workflow compiler (URL validation, dedup) & Playwright runner
│   │   ├── main.py       # API routes & CORS configuration
│   │   ├── models.py     # Workflow & Execution database models
│   │   └── schemas.py    # Request/response Pydantic schemas
│   ├── .env.example
│   └── requirements.txt
├── frontend/             # Next.js 15 + React 19 dashboard
│   ├── app/
│   ├── .env.example
│   └── package.json
├── extension/            # Chrome Manifest V3 recorder
│   ├── manifest.json
│   ├── content.js        # Event capture & serialized storage writes
│   ├── popup.html
│   └── popup.js          # Start / stop & save workflow UI
├── docs/                 # Architecture, security notes & workflow DSL docs
└── docker-compose.yml    # Optional PostgreSQL 16 service
```

### How it works

```mermaid
flowchart LR
    A["Chrome Extension (MV3)"] -->|POST /api/v1/workflows/from-events| B["FastAPI Backend"]
    B -->|Compile & validate| C["SQLite / PostgreSQL"]
    D["Next.js Dashboard"] -->|GET /api/v1/workflows| B
    D -->|POST /api/v1/workflows/{id}/run| B
    B -->|Run steps| E["Local Playwright (Chromium)"]
```

## 📋 Prerequisites

- **Python** 3.11 or 3.12
- **Node.js** 20+ (with `npm`)
- **Google Chrome**
- **Docker** (optional, for PostgreSQL)

## 🚀 Quick Start (Windows PowerShell)

### 1. Backend setup

From the repository root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
python -m playwright install chromium
Copy-Item backend\.env.example backend\.env
```

> **Note:** `backend\.env.example` includes `ALLOWED_REPLAY_HOSTS=example.com,localhost,127.0.0.1`.  
> To allow general public websites (while still blocking localhost/private IPs), leave `ALLOWED_REPLAY_HOSTS=` empty in `backend\.env`.

Start the FastAPI server:

```powershell
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

- API base URL: `http://127.0.0.1:8000`
- Interactive API docs (Swagger): `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

SQLite database is created automatically at `backend/oneclick.db`.

#### Optional: PostgreSQL via Docker

```powershell
docker compose up -d db
```

Then update `DATABASE_URL` in `backend\.env`:

```env
DATABASE_URL=postgresql+psycopg://oneclick:oneclick_dev_password@localhost:5432/oneclick
```

### 2. Frontend setup

In a second terminal:

```powershell
cd frontend
Copy-Item .env.example .env.local
npm install
npm run dev
```

Open `http://localhost:3000`.

### 3. Load the Chrome extension

1. Open `chrome://extensions` in Google Chrome.
2. Enable **Developer mode** (top-right toggle).
3. Click **Load unpacked** and select the `extension` folder in this repository.
4. Pin **OneClick AI Recorder** to your toolbar.
5. Navigate to a website you are authorized to test.
6. Click the extension icon → **Start recording**.
7. Browse / click buttons and links.
8. Click the extension icon → **Stop & save workflow**, enter a name, and save.
   - Cancelling the name prompt keeps the recording active without saving.
9. Open `http://localhost:3000` and click **Refresh workflows**.

### 4. Replay a workflow

On the dashboard, click **▶ Run workflow** on any saved workflow. FastAPI launches a local Chromium browser via Playwright and replays each recorded step.

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Root status message |
| `GET` | `/health` | Health check (`{"status": "ok", "service": "oneclick-api"}`) |
| `GET` | `/api/v1/workflows` | List all saved workflows |
| `POST` | `/api/v1/workflows/from-events` | Compile recorded events and save a workflow |
| `POST` | `/api/v1/workflows/{workflow_id}/run` | Replay a saved workflow locally with Playwright |
| `GET` | `/api/v1/executions` | List the 50 most recent execution records |

### Create a demo workflow via API

```powershell
$body = @{
  name = "Example navigation"
  events = @(
    @{ event_type = "navigate"; url = "https://example.com"; payload = @{} }
  )
} | ConvertTo-Json -Depth 10

Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/workflows/from-events `
  -ContentType "application/json" -Body $body
```

## 🔧 Troubleshooting

- **Extension changes aren't showing up**: Reload the extension in `chrome://extensions` and refresh open tabs.
- **Cannot reach backend from dashboard**: Ensure FastAPI is running on `http://127.0.0.1:8000` and `frontend/.env.local` has `NEXT_PUBLIC_API_URL=http://127.0.0.1:8000`.
- **Replay fails on a click step**: Some sites require authentication, show CAPTCHAs, or dynamically change link text. Use simple, authorized pages with clear accessible button/link names for testing.

## 📚 Documentation

- [Architecture](docs/architecture.md)
- [Workflow DSL v1](docs/workflow-dsl.md)
- [Security Notes](docs/security.md)

## ⚠️ Limitations & Security

- This is a local development prototype, not a production credential manager.
- Automated login replay is intentionally not implemented; never commit `.env`, `.env.local`, or `*.db` files.
- Only automate websites you own or are explicitly authorized to test.
- Do **not** expose the local FastAPI runner server to the public internet.

## 🗺️ Roadmap

- User authentication and recording-session ownership
- Editable workflow review UI and selector confidence scoring
- Secure credential references via OS/cloud secret managers
- Isolated cloud browser workers and job queues
- Snapshots, semantic diffing, and notifications
