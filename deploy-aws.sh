#!/usr/bin/env bash
# EC2 deployment: systemd service with auto-restart.
# Run on the server from this folder, after creating .env from .env.example.
set -euo pipefail

APP_DIR="$(pwd)"
SERVICE=/etc/systemd/system/opus-bot.service

sudo tee "$SERVICE" > /dev/null <<EOF
[Unit]
Description=Opus 5.6 Bot Service
After=network.target

[Service]
WorkingDirectory=$APP_DIR
EnvironmentFile=$APP_DIR/.env
ExecStart=/usr/bin/python3 $APP_DIR/bot.py
Restart=always
RestartSec=3
User=$USER

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable opus-bot
sudo systemctl restart opus-bot
sleep 2
systemctl status opus-bot --no-pager || true
echo "Health check:"
curl -s http://127.0.0.1:${PORT:-8080}/health || true
echo
