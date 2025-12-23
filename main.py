"""
main.py

Entry point for the real-time motion event detection system.
Initializes components and runs the main loop.
"""
import cv2
import datetime
import time
from typing import Optional

from video_processor import VideoProcessor
from event_detector import MotionDetector
from database import EventDatabase
from websocket_client import WebSocketSender


def overlay_text(frame, text: str, pos=(10, 30), color=(0, 255, 0)):
    cv2.putText(frame, text, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)


def main():
    # Configuration
    device_index = 0
    ws_url = "ws://localhost:8000"
    motion_threshold = 5000  # number of changed pixels

    # Initialize components
    vp = VideoProcessor(device_index=device_index)
    if not vp.is_opened():
        print("Error: Could not open webcam. Exiting.")
        return

    detector = MotionDetector(threshold=motion_threshold)
    db = EventDatabase("events.db")
    ws = WebSocketSender(url=ws_url)
    ws.start()

    prev_frame: Optional[object] = None

    try:
        while True:
            ret, frame, fps = vp.read_frame()
            if not ret:
                print("Failed to read frame from webcam")
                break

            # Preprocess current frame
            curr_pre = detector.preprocess(frame)

            # Detect motion between previous and current
            motion, intensity, thresh = detector.detect(prev_frame, curr_pre)

            # Overlay FPS
            overlay_text(frame, f"FPS: {fps:.1f}", pos=(10, 30))

            if motion:
                # Build event
                timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
                event = {
                    "timestamp": timestamp,
                    "event_type": "MOTION_DETECTED",
                    "value": intensity,
                }

                # Send and store event
                try:
                    ws.send(event)
                except Exception as e:
                    print(f"WebSocket send error (ignored): {e}")

                try:
                    db.insert_event(timestamp, event["event_type"], event["value"])
                except Exception as e:
                    print(f"Database insert error: {e}")

                # Overlay alert text
                overlay_text(frame, "MOTION DETECTED", pos=(10, 60), color=(0, 0, 255))
                overlay_text(frame, f"Intensity: {intensity}", pos=(10, 90), color=(0, 0, 255))

            # Optionally show threshold image in small window
            if thresh is not None:
                # Resize thresh for small preview
                preview = cv2.resize(thresh, (320, 240))
                cv2.imshow("motion_mask", preview)

            cv2.imshow("webcam", frame)

            # Update previous frame
            prev_frame = curr_pre

            # Exit on 'q'
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    except KeyboardInterrupt:
        print("Interrupted by user")
    finally:
        print("Cleaning up...")
        ws.stop()
        vp.release()
        db.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
