import json
import logging
import sys
import time
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


logger = logging.getLogger("security-demo")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(logging.Formatter("%(message)s"))
logger.addHandler(handler)
logger.propagate = False


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def emit(level, event, request_id, source_ip, message, **extra):
    record = {
        "timestamp": now(),
        "level": level,
        "service": "auth-api",
        "event": event,
        "request_id": request_id,
        "source_ip": source_ip,
        "message": message,
        **extra,
    }
    logger.info(json.dumps(record, ensure_ascii=False, separators=(",", ":")))


class ApiHandler(BaseHTTPRequestHandler):
    server_version = "CourseAuthAPI/1.0"

    def log_message(self, fmt, *args):
        return

    def request_context(self):
        request_id = self.headers.get("X-Request-ID") or str(uuid.uuid4())
        forwarded = self.headers.get("X-Forwarded-For", "")
        source_ip = forwarded.split(",", 1)[0].strip() or self.client_address[0]
        return request_id, source_ip

    def send_json(self, status, payload, request_id):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Request-ID", request_id)
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        try:
            length = min(int(self.headers.get("Content-Length", "0")), 16_384)
            return json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return None

    def do_GET(self):
        started = time.monotonic()
        request_id, source_ip = self.request_context()

        if self.path == "/health":
            self.send_json(200, {"status": "ok", "service": "auth-api"}, request_id)
            return

        if self.path == "/api/profile":
            if self.headers.get("Authorization") != "Bearer demo-token":
                emit("warning", "access_denied", request_id, source_ip,
                     "profile access denied", path=self.path, status=403)
                self.send_json(403, {"error": "access denied", "request_id": request_id}, request_id)
                return
            duration = round((time.monotonic() - started) * 1000, 2)
            emit("info", "profile_viewed", request_id, source_ip,
                 "profile returned", user="student", path=self.path,
                 status=200, duration_ms=duration)
            self.send_json(200, {"user": "student", "role": "user", "request_id": request_id}, request_id)
            return

        if self.path == "/api/demo/error":
            emit("error", "internal_error", request_id, source_ip,
                 "controlled demonstration error", path=self.path,
                 status=500, error_type="DemoError")
            self.send_json(500, {"error": "controlled demo error", "request_id": request_id}, request_id)
            return

        emit("warning", "route_not_found", request_id, source_ip,
             "unknown API route", path=self.path, status=404)
        self.send_json(404, {"error": "not found", "request_id": request_id}, request_id)

    def do_POST(self):
        started = time.monotonic()
        request_id, source_ip = self.request_context()

        if self.path != "/api/login":
            emit("warning", "route_not_found", request_id, source_ip,
                 "unknown API route", path=self.path, status=404)
            self.send_json(404, {"error": "not found", "request_id": request_id}, request_id)
            return

        payload = self.read_json()
        if payload is None or not isinstance(payload, dict):
            emit("warning", "input_rejected", request_id, source_ip,
                 "invalid JSON body", path=self.path, status=400)
            self.send_json(400, {"error": "invalid JSON", "request_id": request_id}, request_id)
            return

        user = str(payload.get("user", ""))[:64]
        password = str(payload.get("password", ""))
        duration = round((time.monotonic() - started) * 1000, 2)

        if user == "student" and password == "student123":
            emit("info", "auth_success", request_id, source_ip,
                 "authentication succeeded", user=user, path=self.path,
                 status=200, duration_ms=duration)
            self.send_json(200, {"token": "demo-token", "request_id": request_id}, request_id)
            return

        emit("warning", "auth_failed", request_id, source_ip,
             "authentication failed", user=user or "<empty>", path=self.path,
             status=401, duration_ms=duration)
        self.send_json(401, {"error": "invalid credentials", "request_id": request_id}, request_id)


if __name__ == "__main__":
    emit("info", "service_started", "startup", "local", "auth-api started", status=200)
    ThreadingHTTPServer(("0.0.0.0", 8000), ApiHandler).serve_forever()
