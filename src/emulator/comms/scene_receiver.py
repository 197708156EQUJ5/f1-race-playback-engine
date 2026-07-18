import json
import logging
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable


SceneHandler = Callable[[str, dict[str, Any]], None]


class SceneReceiver:

    def __init__(self, host: str, port: int, scene_handler: SceneHandler, base_path: str = "/api", ) -> None:
        self._host = host
        self._port = port
        self._scene_handler = scene_handler
        self._base_path = "/" + base_path.strip("/")

        self._server: ThreadingHTTPServer | None = None
        self._server_thread: threading.Thread | None = None

    def start(self) -> None:
        if self._server is not None:
            return

        receiver = self

        class RequestHandler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:
                receiver._handle_post(self)

            def log_message(self, format_string: str, *args: object) -> None:
                logging.info( "%s - %s", self.address_string(), format_string % args, ) 
        self._server = ThreadingHTTPServer((self._host, self._port), RequestHandler,)

        self._server_thread = threading.Thread(
            target=self._server.serve_forever,
            name="scene-receiver",
            daemon=True,
        )

        self._server_thread.start()

    def stop(self) -> None:
        if self._server is None:
            return

        self._server.shutdown()
        self._server.server_close()

        if self._server_thread is not None:
            self._server_thread.join()

        self._server = None
        self._server_thread = None

    def _handle_post(self, request: BaseHTTPRequestHandler) -> None:
        try:
            endpoint = self._get_endpoint(request.path)

            if endpoint is None:
                self._send_json( request, 404, {"error": "Endpoint not found"}, )
                return

            content_length = int(request.headers.get("Content-Length", "0"))

            if content_length <= 0:
                self._send_json(request, 400, {"error": "Request body is empty"},)
                return

            body = request.rfile.read(content_length)
            scene = json.loads(body.decode("utf-8"))

            if not isinstance(scene, dict):
                self._send_json( request, 400, {"error": "JSON body must be an object"}, )
                return

            self._scene_handler(endpoint, scene)

            self._send_json(request, 200, {"status": "accepted"},)

        except json.JSONDecodeError:
            self._send_json( request, 400, {"error": "Invalid JSON"}, ) 
        except Exception:
            logging.exception("Failed to process scene request")

            self._send_json( request, 500, {"error": "Internal server error"},)

    def _get_endpoint(self, path: str) -> str | None:
        clean_path = path.split("?", maxsplit=1)[0]

        if clean_path == self._base_path:
            return ""

        prefix = self._base_path + "/"

        if not clean_path.startswith(prefix):
            return None

        return clean_path[len(prefix):]

    @staticmethod
    def _send_json( request: BaseHTTPRequestHandler, status_code: int, response_body: dict[str, Any], ) -> None:
        encoded_body = json.dumps(response_body).encode("utf-8")

        request.send_response(status_code)
        request.send_header("Content-Type", "application/json")
        request.send_header("Content-Length", str(len(encoded_body)))
        request.end_headers()
        request.wfile.write(encoded_body)


