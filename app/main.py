
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import PlainTextResponse
from app.config import settings
from app.models import init_db, get_db
from app.storage import insert_message, list_messages
from app.metrics import (
    http_requests_total,
    webhook_requests_total,
    request_latency,
    generate_latest,
)
from app.logging_utils import log_request
import hmac, hashlib, json, time
from datetime import datetime

app = FastAPI()

@app.on_event("startup")
def startup():
    if not settings.WEBHOOK_SECRET:
        raise RuntimeError("WEBHOOK_SECRET missing")
    init_db()

@app.middleware("http")
async def observability(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    request_latency.observe((time.time() - start) * 1000)
    http_requests_total.labels(request.url.path, response.status_code).inc()
    log_request(request, response.status_code, start)
    return response

@app.get("/health/live")
def live():
    return {"status":"live"}

@app.get("/health/ready")
def ready():
    try:
        db = get_db()
        db.execute("SELECT 1")
        db.close()
        return {"status":"ready"}
    except:
        raise HTTPException(503)

@app.post("/webhook")
async def webhook(request: Request):
    body = await request.body()
    sig = request.headers.get("X-Signature")
    expected = hmac.new(
        settings.WEBHOOK_SECRET.encode(), body, hashlib.sha256
    ).hexdigest()

    if not sig or not hmac.compare_digest(sig, expected):
        webhook_requests_total.labels("invalid_signature").inc()
        raise HTTPException(401, detail="invalid signature")

    data = json.loads(body)
    result = insert_message(data)
    webhook_requests_total.labels(result).inc()
    return {"status":"ok"}

@app.get("/messages")
def messages(limit: int = 50, offset: int = 0, from_: str = None, since: str = None, q: str = None):
    rows, total = list_messages(
        {"from": from_, "since": since, "q": q}, limit, offset
    )
    return {
        "data":[dict(r) for r in rows],
        "total": total,
        "limit": limit,
        "offset": offset
    }

@app.get("/stats")
def stats():
    db = get_db()
    total = db.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
    senders = db.execute(
        "SELECT from_msisdn, COUNT(*) c FROM messages GROUP BY from_msisdn ORDER BY c DESC LIMIT 10"
    ).fetchall()
    first = db.execute("SELECT MIN(ts) FROM messages").fetchone()[0]
    last = db.execute("SELECT MAX(ts) FROM messages").fetchone()[0]
    db.close()

    return {
        "total_messages": total,
        "senders_count": len(senders),
        "messages_per_sender": [
            {"from": r["from_msisdn"], "count": r["c"]} for r in senders
        ],
        "first_message_ts": first,
        "last_message_ts": last
    }

@app.get("/metrics", response_class=PlainTextResponse)
def metrics():
    return generate_latest()
