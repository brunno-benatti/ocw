import os
import shutil
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

CURL = shutil.which("curl.exe")
ORIGIN = "http://127.0.0.1:18080"
MODEL = "qwen3.5:4b"
LIMIT = 32 * 1024 * 1024

GET_PATHS = {
    "/api/tags",
    "/api/version",
    "/api/ps",
    "/v1/models",
}

POST_PATHS = {
    "/api/show",
    "/api/chat",
    "/api/generate",
    "/v1/chat/completions",
    "/v1/completions",
    "/v1/responses",
}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def relay(self):
        self.close_connection = True

        allowed = (
            GET_PATHS if self.command == "GET"
            else POST_PATHS
        )

        if self.path not in allowed:
            self.send_error(403, "Endpoint not allowed")
            return

        if self.headers.get("Transfer-Encoding"):
            self.send_error(501, "Chunked request body not supported")
            return

        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 <= size <= LIMIT:
                raise ValueError()
        except ValueError:
            self.send_error(400, "Invalid body size")
            return

        body = self.rfile.read(size) if size else b""

        if len(body) != size:
            self.send_error(400, "Incomplete request body")
            return

        if self.command == "POST":
            import json

            try:
                payload = json.loads(body)
                requested = payload.get("model") or payload.get("name")
                if requested != MODEL:
                    self.send_error(403, "Model not allowed")
                    return
            except (ValueError, AttributeError, TypeError):
                self.send_error(400, "Invalid JSON")
                return

        args = [
            CURL,
            "--disable",
            "--noproxy", "*",
            "--proto", "=http",
            "--http1.1",
            "--globoff",
            "--path-as-is",
            "--silent",
            "--show-error",
            "--include",
            "--raw",
            "--no-buffer",
            "--connect-timeout", "5",
            "--max-time", "1800",
            "--header", "Connection: close",
            "--header", "Expect:",
        ]

        for header in ("Content-Type", "Accept"):
            if self.headers.get(header):
                args += [
                    "--header",
                    header + ": " + self.headers[header],
                ]

        if self.command == "POST":
            args += ["--data-binary", "@-"]

        args += ["--request", self.command, ORIGIN + self.path]

        started = False
        proc = None

        try:
            proc = subprocess.Popen(
                args,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
            )

            if self.command == "POST":
                proc.stdin.write(body)

            proc.stdin.close()

            # Encaminhar a resposta progressivamente,
            # inclusive respostas HTTP em streaming.
            while True:
                part = os.read(proc.stdout.fileno(), 65536)

                if not part:
                    break

                started = True
                self.wfile.write(part)
                self.wfile.flush()

            rc = proc.wait()

            if rc and not started:
                self.send_error(502, f"Windows curl failed: {rc}")
            elif not started:
                self.send_error(502, "Empty upstream response")

        except (BrokenPipeError, ConnectionResetError):
            pass

        except OSError as exc:
            if not started:
                self.send_error(502, str(exc))

        finally:
            if proc is not None:
                if proc.poll() is None:
                    proc.kill()

                proc.wait()

                if proc.stdout:
                    proc.stdout.close()

    do_GET = relay
    do_POST = relay


server = ThreadingHTTPServer(("127.0.0.1", 18081), Handler)

print("READY: 127.0.0.1:18081", flush=True)
server.serve_forever()
