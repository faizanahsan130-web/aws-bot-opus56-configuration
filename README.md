# AWS Bot Configuration for Opus 5.6

Bot service setup package: environment configuration, deployment, health
checks, and troubleshooting. Python 3 standard library only, nothing to install.

## What is included
- `bot.py` — bot service with `/health` and `/webhook` endpoints
- `.env.example` — configuration template (names only, no values)
- `deploy-aws.sh` — EC2 setup script (systemd service, auto-restart)
- `test_bot.py` — local tests for health + webhook

## Configuration
Copy `.env.example` to `.env` **on the server only** and fill in:
- `MODEL_NAME` — model identifier (default `opus-5.6`)
- `MODEL_API_URL` — model endpoint
- `MODEL_API_KEY` — API key (server environment only, never commit)
- `PORT` / `HOST` — bind settings

Without `MODEL_API_URL`/`MODEL_API_KEY` the bot runs in demo mode, so the
whole setup can be verified before any key is added.

## Run locally
```bash
python3 bot.py
curl http://127.0.0.1:8080/health
curl -X POST http://127.0.0.1:8080/webhook -H 'Content-Type: application/json' -d '{"message":"hello"}'
```

## Deploy on AWS EC2
1. Launch an Ubuntu EC2 instance, open the bot port in the security group.
2. Copy this folder to the server.
3. Create `.env` on the server from `.env.example`.
4. Run `bash deploy-aws.sh` — installs a systemd service with auto-restart.
5. Verify `curl http://<server-ip>:8080/health`.

## Troubleshooting checklist
- Bot not responding: `systemctl status opus-bot`, then `journalctl -u opus-bot -n 50`
- Port blocked: check the EC2 security group inbound rule for the bot port
- Demo mode instead of live: `MODEL_API_URL`/`MODEL_API_KEY` missing in server `.env`
- Model call failed: check endpoint URL, key validity, and outbound network access
- After reboot: systemd service is enabled, bot restarts automatically

## Security
- Real `.env` never goes to GitHub; only `.env.example` with empty placeholders.
- API key lives in the server environment only.
