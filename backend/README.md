# InternTrack AI — Live Official Portal Sync Backend (FastAPI)

## Quick Start
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## Endpoints
- `GET /api/health` — Returns server UTC timestamp & active monitored source count.
- `POST /api/sync/run` — Runs an immediate robots.txt-compliant check across official IIT/NIT/IIIT/ISRO/ETH portals.
- `GET /api/sync/logs` — Returns recent monitoring logs & content hashes.
- `GET /api/stream` — Server-Sent Events (SSE) stream for live updates in the InternTrack AI frontend.
