#!/usr/bin/env python3
"""AWS Bot Configuration demo for Opus 5.6.

Zero-dependency Python bot service:
- GET /health        -> {"ok": true, "model": ..., "version": ...}
- POST /webhook      -> accepts {"message": "..."} and returns a structured reply
- Reads config from environment variables only. No secrets in code.
- Model endpoint is configurable: set MODEL_API_URL + MODEL_API_KEY in the
  server environment (never commit a real .env). Without them, the bot runs
  in echo/demo mode so setup can be verified before keys are added.
"""
import json
import os
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MODEL_NAME = os.environ.get("MODEL_NAME", "opus-5.6")
MODEL_API_URL = os.environ.get("MODEL_API_URL", "")
MODEL_API_KEY = os.environ.get("MODEL_API_KEY", "")
PORT = int(os.environ.get("PORT", "8080"))
HOST = os.environ.get("HOST", "0.0.0.0")
VERSION = "1.0.0"


def call_model(message: str) -> dict:
    if not MODEL_API_URL or not MODEL_API_KEY:
        return {
            "reply": f"[demo mode] Bot received: {message}",
            "mode": "demo",
            "note": "Set MODEL_API_URL and MODEL_API_KEY in the server environment for live replies.",
        }
    payload = json.dumps({"model": MODEL_NAME, "message": message}).encode()
    req = urllib.request.Request(
        MODEL_API_URL,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {MODEL_API_KEY}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode())
    return {"reply": data.get("reply", ""), "mode": "live", "raw": data}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, obj: dict) -> None:
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"ok": True, "model": MODEL_NAME, "version": VERSION,
                             "mode": "live" if MODEL_API_URL and MODEL_API_KEY else "demo"})
        else:
            self._send(404, {"ok": False, "error": "not_found"})

    def do_POST(self):
        if self.path != "/webhook":
            self._send(404, {"ok": False, "error": "not_found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length) or b"{}")
            message = str(data.get("message", "")).strip()
            if not message:
                self._send(400, {"ok": False, "error": "message_required"})
                return
            result = call_model(message)
            self._send(200, {"ok": True, "model": MODEL_NAME, **result})
        except Exception as exc:  # keep the bot up, report cleanly
            self._send(502, {"ok": False, "error": "model_call_failed", "detail": str(exc)})

    def log_message(self, fmt, *args):
        print(f"{self.address_string()} - {fmt % args}", flush=True)


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Bot listening on {HOST}:{PORT} model={MODEL_NAME}", flush=True)
    server.serve_forever()
