#!/usr/bin/env python3
"""Local tests: start bot on a test port, check /health and /webhook."""
import json
import os
import subprocess
import sys
import time
import urllib.request

PORT = "18099"
env = {**os.environ, "PORT": PORT, "HOST": "127.0.0.1"}
proc = subprocess.Popen([sys.executable, "bot.py"], env=env,
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
try:
    time.sleep(1.5)
    health = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=5).read())
    assert health["ok"] is True and health["model"] == "opus-5.6", health
    req = urllib.request.Request(
        f"http://127.0.0.1:{PORT}/webhook",
        data=json.dumps({"message": "hello"}).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    reply = json.loads(urllib.request.urlopen(req, timeout=5).read())
    assert reply["ok"] is True and "hello" in reply["reply"], reply
    print("PASS health:", health)
    print("PASS webhook:", reply)
finally:
    proc.terminate()
