# Swiftly

Customer-support triage demo: a React UI and FastAPI backend classify tickets, estimate urgency, retrieve help articles, and suggest a reply.

The default configuration uses mock tools, so the app runs locally without Oracle Cloud credentials, paid APIs, or external services.

## Local demo (mocks)

```bash
cp triage_agent/.env.example triage_agent/.env
cp triage_frontend/.env.example triage_frontend/.env.local

# API
cd triage_agent
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn api:app --reload --port 8000

# UI (another terminal)
cd triage_frontend
npm ci
npm start
```

Open [http://localhost:3000](http://localhost:3000). The UI calls `REACT_APP_API_URL` (default `http://localhost:8000`).

## Docker Compose

```bash
cp triage_agent/.env.example triage_agent/.env
docker compose up --build
```

- Frontend: [http://localhost:3000](http://localhost:3000)
- Backend: [http://localhost:8000](http://localhost:8000)
- RAG (mock by default): [http://localhost:8001](http://localhost:8001)

Compose does not copy the Oracle wallet into images. Real RAG needs `USE_MOCK_RAG=false`, database variables from `.env`, and a runtime wallet mount.

## Configuration

See [`triage_agent/.env.example`](triage_agent/.env.example) for feature flags, local endpoints, and placeholders for OCI and Autonomous Database.

Keep `.env`, wallets, API keys, and datasets out of Git.

## Optional OCI deployment

`.github/workflows/deploy.yml` is a manual reference workflow (`workflow_dispatch`). It does not run on push to `main`. Configure GitHub Secrets and Variables before using it.
