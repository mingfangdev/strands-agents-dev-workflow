import threading
import time
from http.server import BaseHTTPRequestHandler
from http.server import HTTPServer
from typing import Any
from urllib.parse import parse_qs
from urllib.parse import urlparse

from ..utils.logger import logger


class OAuthHTTPServer(HTTPServer):
    """Custom HTTPServer that can store OAuth results."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.oauth_result: Any = None


class OAuthCallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_url = urlparse(self.path)
        if parsed_url.path != "/oauth/callback":
            self.send_response(404)
            self.send_header("Content-type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Not Found")
            return
        query_params = parse_qs(parsed_url.query)
        code = query_params.get("code", [None])[0]
        state = query_params.get("state", [None])[0]
        error = query_params.get("error", [None])[0]
        if error:
            error_description = query_params.get(
                "error_description", ["Unknown error"]
            )[0]
            self.send_response(400)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            html = f"""
            <html>
            <head><title>OAuth Error</title></head>
            <body>
                <h1>Authorization Failed</h1>
                <p>Error: {error}</p>
                <p>Description: {error_description}</p>
                <p>You can close this window and try again.</p>
            </body>
            </html>
            """
            self.wfile.write(html.encode())
            self.server.oauth_result = {
                "error": error,
                "error_description": error_description,
            }
        elif code and state:
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            html = """
            <html>
            <head><title>Authorization Successful</title></head>
            <body>
                <h1>Authorization Successful!</h1>
                <p>You have successfully authorized the application.</p>
                <p>You can close this window and return to the application.</p>
                <script>
                    setTimeout(function() { window.close(); }, 3000);
                </script>
            </body>
            </html>
            """
            self.wfile.write(html.encode())
            self.server.oauth_result = {"code": code, "state": state}
        else:
            self.send_response(400)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            html = """
            <html>
            <head><title>Invalid Callback</title></head>
            <body>
                <h1>Invalid OAuth Callback</h1>
                <p>The callback URL is missing required parameters.</p>
                <p>You can close this window and try again.</p>
            </body>
            </html>
            """
            self.wfile.write(html.encode())

    def log_message(self, format, *args):
        pass


class OAuthCallbackServer:
    def __init__(self, port: int = 8080):
        self.port = port
        self.server: OAuthHTTPServer | None = None
        self.server_thread: threading.Thread | None = None

    def start(self) -> tuple[str, int]:
        try:
            self.server = OAuthHTTPServer(
                ("localhost", self.port), OAuthCallbackHandler
            )
            self.server.oauth_result = None
            self.server_thread = threading.Thread(
                target=self.server.serve_forever,
                daemon=True,
                name="OAuthCallbackServer",
            )
            self.server_thread.start()
            callback_url = f"http://localhost:{self.port}/oauth/callback"
            logger.info(f"OAuth callback server started on {callback_url}")
            return callback_url, self.port
        except OSError as e:
            if e.errno == 48:
                return self._try_next_port()
            else:
                raise

    def _try_next_port(self) -> tuple[str, int]:
        for port in range(self.port + 1, self.port + 10):
            try:
                self.port = port
                return self.start()
            except OSError:
                continue
        raise RuntimeError("No available ports for OAuth callback server")

    def wait_for_callback(self, timeout: int = 300) -> dict | None:
        start_time = time.time()
        while time.time() - start_time < timeout:
            if (
                self.server
                and hasattr(self.server, "oauth_result")
                and self.server.oauth_result
            ):
                result = self.server.oauth_result
                self.stop()
                return result
            time.sleep(0.5)
        self.stop()
        return None

    def stop(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            logger.info("OAuth callback server stopped")
        if self.server_thread and self.server_thread.is_alive():
            self.server_thread.join(timeout=2)
