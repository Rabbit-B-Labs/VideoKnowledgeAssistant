from __future__ import annotations

import json
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from app.config import BROWSER_HOST, BROWSER_PORT


class BrowserBridge:
    def __init__(self, host: str = BROWSER_HOST, port: int = BROWSER_PORT):
        self.host = host
        self.port = port
        self._server: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None
        self.last_seen_status: dict[str, Any] = {}
        self.pending_command: str | None = None

    def start(self) -> None:
        if self._server:
            return
        bridge = self

        class Handler(BaseHTTPRequestHandler):
            def _send(self, status: int, body: dict[str, Any]) -> None:
                payload = json.dumps(body).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
                self.send_header("Access-Control-Allow-Headers", "Content-Type")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def do_OPTIONS(self) -> None:
                self._send(200, {"ok": True})

            def do_GET(self) -> None:
                if self.path.startswith("/command"):
                    command = bridge.pending_command
                    bridge.pending_command = None
                    self._send(200, {"command": command})
                elif self.path.startswith("/status"):
                    self._send(200, {"ok": True, "last_seen": bridge.last_seen_status})
                else:
                    self._send(404, {"error": "unknown endpoint"})

            def do_POST(self) -> None:
                length = int(self.headers.get("Content-Length", "0") or "0")
                raw = self.rfile.read(length) if length else b"{}"
                try:
                    data = json.loads(raw.decode("utf-8"))
                except json.JSONDecodeError:
                    data = {}
                if self.path.startswith("/status"):
                    bridge.last_seen_status = data
                    self._send(200, {"ok": True})
                else:
                    self._send(404, {"error": "unknown endpoint"})

            def log_message(self, *_args: Any) -> None:
                return

        self._server = ThreadingHTTPServer((self.host, self.port), Handler)
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        if self._server:
            self._server.shutdown()
            self._server.server_close()
        self._server = None
        self._thread = None

    def pause_video(self) -> None:
        self.pending_command = "pause"

    def resume_video(self) -> None:
        self.pending_command = "resume"

    def is_port_available(self) -> bool:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            return probe.connect_ex((self.host, self.port)) != 0

