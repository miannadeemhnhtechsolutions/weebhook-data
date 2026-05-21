import json
import uuid
from datetime import datetime, timezone
from pathlib import Path


import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

STORAGE_DIR = Path(__file__).resolve().parent / "webhook_data"
STORAGE_DIR.mkdir(exist_ok=True)

app = FastAPI(title="Webhook Tester", version="1.0.0")


@app.get("/")
def root():
    return {
        "ok": True,
        "message": "POST JSON body to /webhook — har request webhook_data/ mein save ho jayegi.",
        "endpoints": {"webhook": "/webhook", "health": "/health"},
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.api_route("/webhook", methods=["POST", "PUT", "PATCH"])
async def receive_webhook(request: Request):
    raw = await request.body()
    content_type = request.headers.get("content-type", "")

    if "application/json" in content_type or raw.strip().startswith((b"{", b"[")):
        try:
            parsed = json.loads(raw.decode("utf-8") if raw else "null")
        except json.JSONDecodeError:
            parsed = {"_parse_error": True, "_raw_text": raw.decode("utf-8", errors="replace")}
    else:
        parsed = (
            {"_raw_text": raw.decode("utf-8", errors="replace")}
            if raw
            else None
        )

    received_at = datetime.now(timezone.utc).isoformat()
    record = {
        "received_at": received_at,
        "method": request.method,
        "path": str(request.url.path),
        "query": dict(request.query_params),
        "headers": {k: v for k, v in request.headers.items()},
        "body": parsed,
    }

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    short_id = uuid.uuid4().hex[:8]
    filename = STORAGE_DIR / f"webhook_{stamp}_{short_id}.json"
    filename.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")

    return JSONResponse(
        status_code=200,
        content={
            "ok": True,
            "saved": filename.name,
            "received_at": received_at,
        },
    )

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)