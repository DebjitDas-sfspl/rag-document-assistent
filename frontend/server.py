"""Serve the static frontend and proxy API requests to FastAPI."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from urllib.parse import unquote
import json
import os
from pathlib import Path
import sqlite3
import select
import socket
from urllib.parse import urlsplit

FRONTEND_DIR = Path(__file__).resolve().parent
BACKEND_URL = os.environ.get("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")
PROJECT_DIR = FRONTEND_DIR.parent


def get_database_path():
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        env_file = PROJECT_DIR / ".env"
        if env_file.exists():
            for line in env_file.read_text(encoding="utf-8").splitlines():
                if line.strip().startswith("DATABASE_URL="):
                    database_url = line.split("=", 1)[1].strip().strip("\"'")
                    break
    if not database_url:
        return PROJECT_DIR / "backend" / "documents.db"
    if not database_url.startswith("sqlite:///"):
        return None
    raw_path = unquote(database_url.removeprefix("sqlite:///"))
    path = Path(raw_path)
    return path if path.is_absolute() else PROJECT_DIR / path


class FrontendHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(FRONTEND_DIR), **kwargs)

    def _proxy_api(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
        headers = {
            key: value
            for key, value in self.headers.items()
            if key.lower() in {"content-type", "accept"}
        }
        request = Request(
            f"{BACKEND_URL}{self.path}",
            data=body if self.command in {"POST", "PUT", "PATCH"} else None,
            headers=headers,
            method=self.command,
        )
        try:
            response = urlopen(request, timeout=300)
        except HTTPError as error:
            response = error
        except URLError as error:
            message = f"Backend unavailable at {BACKEND_URL}: {error.reason}".encode()
            self.send_response(502)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(message)))
            self.end_headers()
            self.wfile.write(message)
            return
        payload = response.read()
        self.send_response(response.status)
        for key, value in response.headers.items():
            if key.lower() not in {"content-length", "transfer-encoding", "connection", "content-encoding"}:
                self.send_header(key, value)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path == "/local-api/documents":
            self._list_documents()
            return
        if self.path.startswith("/api/"):
            if self.headers.get("Upgrade", "").lower() == "websocket":
                self._proxy_websocket()
            else:
                self._proxy_api()
        else:
            super().do_GET()

    def _proxy_websocket(self):
        """Tunnel a browser WebSocket upgrade to the FastAPI backend."""
        backend = urlsplit(BACKEND_URL)
        backend_host = backend.hostname
        backend_port = backend.port or (443 if backend.scheme == "https" else 80)
        if not backend_host:
            self.send_error(502, "Invalid backend URL")
            return

        try:
            upstream = socket.create_connection((backend_host, backend_port), timeout=10)
            upstream.settimeout(None)
            request_lines = [f"GET {self.path} HTTP/1.1\r\n"]
            for name, value in self.headers.items():
                if name.lower() != "host":
                    request_lines.append(f"{name}: {value}\r\n")
            request_lines.append(f"Host: {backend.netloc}\r\n\r\n")
            upstream.sendall("".join(request_lines).encode("latin-1"))

            response = bytearray()
            while b"\r\n\r\n" not in response:
                chunk = upstream.recv(4096)
                if not chunk:
                    raise ConnectionError("Backend closed the WebSocket handshake")
                response.extend(chunk)
                if len(response) > 65536:
                    raise ConnectionError("WebSocket handshake response is too large")
            self.connection.sendall(response)
            self._websocket_upgraded = True

            sockets = [self.connection, upstream]
            while True:
                readable, _, exceptional = select.select(sockets, [], sockets)
                if exceptional:
                    break
                for source in readable:
                    payload = source.recv(65536)
                    if not payload:
                        return
                    target = upstream if source is self.connection else self.connection
                    target.sendall(payload)
        except (OSError, ConnectionError) as error:
            # Before the upgrade is accepted, report a normal HTTP error.
            if not getattr(self, "_websocket_upgraded", False):
                self.send_error(502, f"WebSocket backend unavailable: {error}")
        finally:
            try:
                upstream.close()
            except (UnboundLocalError, OSError):
                pass

    def _list_documents(self):
        database_path = get_database_path()
        documents = []
        if database_path and database_path.is_file():
            try:
                connection = sqlite3.connect(f"file:{database_path}?mode=ro", uri=True)
                connection.row_factory = sqlite3.Row
                rows = connection.execute(
                    "SELECT id, filename, file_size, content_type, status, uploaded_at "
                    "FROM documents ORDER BY uploaded_at DESC"
                ).fetchall()
                documents = [dict(row) for row in rows]
                connection.close()
            except sqlite3.Error as error:
                payload = json.dumps({"detail": f"Could not read document library: {error}"}).encode()
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
                return
        payload = json.dumps(documents).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_POST(self):
        if self.path.startswith("/api/"):
            self._proxy_api()
        else:
            self.send_error(404)


if __name__ == "__main__":
    host = os.environ.get("FRONTEND_HOST", "127.0.0.1")
    port = int(os.environ.get("FRONTEND_PORT", "5500"))
    print(f"Frontend: http://{host}:{port}")
    print(f"Backend proxy: {BACKEND_URL}")
    ThreadingHTTPServer((host, port), FrontendHandler).serve_forever()
