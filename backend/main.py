import asyncio
import json
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from scheduler import check_official_sources, monitoring_logs, source_state

scheduler = AsyncIOScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.add_job(check_official_sources, "interval", minutes=30, id="portal_sync")
    scheduler.start()
    yield
    scheduler.shutdown()


app = FastAPI(title="InternTrack AI — Live Portal Sync API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health():
    return {"status": "ok", "server_time": datetime.now(timezone.utc).isoformat(), "sources_tracked": len(source_state)}


@app.post("/api/sync/run")
async def trigger_sync():
    await check_official_sources()
    return {"status": "completed", "checked_at": datetime.now(timezone.utc).isoformat(), "logs": monitoring_logs[-10:]}


@app.get("/api/sync/logs")
async def get_logs():
    return {"logs": monitoring_logs[-30:], "sources": source_state}


@app.get("/api/stream")
async def sse_stream():
    async def event_generator():
        last_len = len(monitoring_logs)
        while True:
            await asyncio.sleep(5)
            now = datetime.now(timezone.utc).isoformat()
            if len(monitoring_logs) != last_len:
                last_len = len(monitoring_logs)
                payload = json.dumps({"type": "sync_update", "server_time": now, "latest": monitoring_logs[-1]})
                yield f"data: {payload}\n\n"
            else:
                yield f"data: {json.dumps({'type': 'heartbeat', 'server_time': now})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
