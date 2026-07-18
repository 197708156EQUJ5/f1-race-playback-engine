import logging
import queue
import threading
import requests
from dataclasses import dataclass
from typing import Any
from urllib.parse import urljoin

@dataclass(frozen=True)
class JsonRequest:
    url: str
    payload: dict[str, Any]



class SceneSender:

    def __init__(self, endpoint_url: str, timeout_seconds: float = 10.0, queue_size: int = 1000,) -> None:
        self._endpoint_url = endpoint_url.rstrip("/") + "/"
        self._timeout_seconds = timeout_seconds

        self._queue: queue.Queue[dict[str, Any] | None] = queue.Queue(maxsize=queue_size)
        self._session = requests.Session()

        self._worker_thread = threading.Thread(
            target=self._process_queue,
            name="scene-sender",
            daemon=True,
        )

        self._worker_thread.start()


    def send(self, endpoint: str, payload: dict[str, Any]) -> None:
        """Queue a JSON payload for asynchronous delivery."""
        request = JsonRequest(
            url = urljoin(self._endpoint_url, endpoint.lstrip("/")),
            payload = payload.copy()
        )
        self._queue.put(request)


    def close(self, wait: bool = True) -> None:
        """Stop accepting work and shut down the worker thread."""
        self._queue.put(None)

        if wait:
            self._worker_thread.join()

        self._session.close()


    def _process_queue(self) -> None:
        while True:
            request = self._queue.get()

            try:
                if request is None:
                    return

                self._post(request)
            finally:
                self._queue.task_done()


    def _post(self, request: JsonRequest) -> None:
        try:
            response = self._session.post(
                request.url,
                json=request.payload,
                timeout=self._timeout_seconds,
            )
            response.raise_for_status()

        except requests.RequestException:
            logging.exception("Failed to send JSON to %s", request.url)


    def __enter__(self) -> "SceneSender":
        return self


    def __exit__(self, *_: object) -> None:
        self.close()


