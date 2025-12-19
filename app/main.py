import hmac
import hashlib
from fastapi import Header
from app.storage import insert_message
from app.schemas import WebhookPayload
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.config import settings
from app.logging_utils import logger
from app.models import init_db
from app.storage import check_db_health
from fastapi import Request, HTTPException
import time
from fastapi import Query
from app.storage import fetch_messages, get_stats
from app.metrics import record_http, record_webhook

import uuid

app = FastAPI(title="Lyftr AI - Backend (Phase A skeleton)")




@app.middleware("http")
async def request_context(request, call_next):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id

    start = time.time()
    response = await call_next(request)
    duration = round((time.time() - start) * 1000, 2)

    logger.info(
        "request",
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        status=response.status_code,
        latency_ms=duration,
    )

    response.headers["X-Request-ID"] = request_id
    record_http(request.url.path, response.status_code)
    return response


@app.middleware("http")
async def log_requests(request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start

    # record_request was undefined; use record_http to track HTTP request counts
    # (`record_http` accepts path and status)
    record_http(request.url.path, response.status_code)

    logger.info(
        "request",
        method=request.method,
        path=request.url.path,
        status=response.status_code,
        duration_ms=round(duration * 1000, 2),
    )
    return response

@app.get("/messages")
async def get_messages(
    limit: int = Query(50, le=100),
    offset: int = Query(0),
    sender: str | None = Query(None, alias="from"),
    receiver: str | None = Query(None),
    since: str | None = None,
    q: str | None = None,
):
    return fetch_messages(limit, offset, sender, receiver, since, q)



@app.get("/stats")
async def stats():
    return get_stats()


@app.get("/metrics")
async def metrics():
    return render_metrics()


def verify_signature(secret: str, body: bytes, signature: str) -> bool:
    computed = hmac.new(
        secret.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(computed, signature)

@app.on_event("startup")
async def startup_event():
    init_db()
    logger.info(
        "app_startup",
        settings=dict(
            database_url=settings.DATABASE_URL,
            webhook_secret_set=bool(settings.WEBHOOK_SECRET),
            log_level=settings.LOG_LEVEL,
        ),
    )

@app.get("/", response_class=JSONResponse)
async def root():
    return {"message": "Lyftr Backend skeleton (Phase A). See /health/* endpoints."}

@app.get("/health/live")
async def health_live():
    # liveness: app process is up
    return JSONResponse(status_code=200, content={"status": "live"})

@app.get("/health/ready")
async def health_ready():
    if not settings.WEBHOOK_SECRET:
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "reason": "missing_webhook_secret"},
        )

    if not check_db_health():
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "reason": "db_unavailable"},
        )

    return JSONResponse(status_code=200, content={"status": "ready"})

@app.post("/webhook")
async def webhook(
    request: Request,
    x_signature: str = Header(None)
):
    raw_body = await request.body()

    # Signature check
    if not x_signature or not verify_signature(
        settings.WEBHOOK_SECRET, raw_body, x_signature
    ):
        raise HTTPException(status_code=401, detail="invalid signature")

    # Validate payload
    payload = WebhookPayload.model_validate_json(raw_body)

    # Insert into DB (idempotent)
    inserted = insert_message(payload.model_dump(by_alias=True))

    # REQUIRED structured result logging 
    result = "created" if inserted else "duplicate"

    logger.info(
        "webhook_processed",
        request_id=request.state.request_id,
        message_id=payload.message_id,
        dup=not inserted,
        result=result,
    )

    # Metrics (if enabled)
    record_webhook(result)

    return {"status": "ok"}
