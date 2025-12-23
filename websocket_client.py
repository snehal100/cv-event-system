"""
websocket_client.py

Contains WebSocketSender which sends JSON events to a WebSocket server.

Design: simple, robust sender running a background worker that opens a short-lived
WebSocket connection per message. Failures are caught and printed; they do not crash
the main application.
"""
import threading
import queue
import time
import json
from typing import Dict, Any

try:
    # websocket-client package; install with `pip install websocket-client`
    from websocket import create_connection
except Exception:
    create_connection = None  # type: ignore


class WebSocketSender:
    """Background sender that posts JSON events to a WebSocket server.

    Notes:
    - Uses short-lived connections (one per message) to keep implementation simple.
    - Any WebSocket exceptions are caught and logged; they don't raise.
    """

    def __init__(self, url: str = "ws://localhost:8000", timeout: float = 3.0):
        self.url = url
        self.timeout = timeout
        self._queue: queue.Queue = queue.Queue()
        self._stop_event = threading.Event()
        self._thread: threading.Thread = threading.Thread(target=self._worker, daemon=True)

    def start(self) -> None:
        if create_connection is None:
            print("websocket-client not available. WebSocketSender will be disabled.")
            return
        self._stop_event.clear()
        if not self._thread.is_alive():
            self._thread = threading.Thread(target=self._worker, daemon=True)
            self._thread.start()

    def send(self, event: Dict[str, Any]) -> None:
        """Queue a serializable event (dict) to be sent as JSON.

        This is non-blocking from the caller's perspective.
        """
        try:
            self._queue.put_nowait(event)
        except queue.Full:
            print("WebSocket queue full; dropping event")

    def _worker(self) -> None:
        while not self._stop_event.is_set():
            try:
                event = self._queue.get(timeout=0.5)
            except queue.Empty:
                continue

            try:
                if create_connection is None:
                    # No library available; skip sending but avoid crashing
                    continue

                # Open a short-lived connection; this keeps logic simple and resilient.
                ws = create_connection(self.url, timeout=self.timeout)
                ws.send(json.dumps(event))
                ws.close()
            except Exception:
                # Do not raise; silently continue on any error (server unavailable, network, etc)
                pass

    def stop(self) -> None:
        self._stop_event.set()
        # Drain the queue to attempt sends before stopping (optional)
        # Wait a short time for the thread to finish
        if self._thread.is_alive():
            self._thread.join(timeout=1.0)


if __name__ == "__main__":
    # quick smoke example
    sender = WebSocketSender()
    sender.start()
    sender.send({"timestamp": "2025-01-01T00:00:00Z", "event_type": "MOTION_DETECTED", "value": 123})
    time.sleep(1)
    sender.stop()
