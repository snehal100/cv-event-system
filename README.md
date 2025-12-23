# Real-time Motion Event Detection System

This project is a modular, real-time computer vision pipeline that captures webcam frames, detects motion-based events, sends events to a WebSocket backend, and stores events locally in an SQLite database.

## Files
- `video_processor.py`: `VideoProcessor` — webcam capture and FPS calculation.
- `event_detector.py`: `MotionDetector` — motion detection using frame differencing.
- `database.py`: `EventDatabase` — SQLite storage for detected events (`events.db`).
- `websocket_client.py`: `WebSocketSender` — sends event JSON to a WebSocket server.
- `main.py`: Entry point that wires everything together and displays the webcam feed.
- `requirements.txt`: Python dependencies.

## Installation
1. Create a virtual environment (recommended).
2. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Note: OpenCV may require additional build dependencies on some platforms.

## Usage
Run the main app:

```powershell
python main.py
```

Default behavior:
- Reads from webcam device index `0`.
- Sends JSON events to `ws://localhost:8000` (configurable in `main.py`).
- Stores events in `events.db` in the project folder.
- Press `q` to quit.

## Event Format
Each event sent/stored contains:

- `timestamp` (UTC ISO 8601 string)
- `event_type` (string; currently `MOTION_DETECTED`)
- `value` (integer: motion intensity - number of changed pixels)

## Notes
- WebSocket send errors are logged but do not crash the app.
- The WebSocket sender uses short-lived connections for simplicity.

Feel free to tweak `motion_threshold` in `main.py` to adjust sensitivity.
