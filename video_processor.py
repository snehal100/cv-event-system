"""
video_processor.py

Contains VideoProcessor class which handles webcam capture and FPS calculation.
"""
import cv2
import time
from typing import Tuple, Optional


class VideoProcessor:
    """Handles video capture from webcam and FPS calculation.

    Attributes:
        device_index: Webcam device index (default 0)
        capture: OpenCV VideoCapture object
    """

    def __init__(self, device_index: int = 0, width: int = 640, height: int = 480):
        self.device_index = device_index
        self.capture = cv2.VideoCapture(self.device_index)
        # Try to set resolution (may be ignored by some cameras)
        self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

        self._last_time = time.time()
        self._fps = 0.0

    def is_opened(self) -> bool:
        return self.capture.isOpened()

    def read_frame(self) -> Tuple[bool, Optional[object], float]:
        """Read a frame and return (ret, frame, fps).

        FPS is computed per-frame as 1/delta_time and lightly smoothed.
        """
        ret, frame = self.capture.read()
        now = time.time()
        dt = now - self._last_time if (now - self._last_time) > 0 else 1e-6
        instant_fps = 1.0 / dt
        # Smooth FPS with small weight
        self._fps = (self._fps * 0.85) + (instant_fps * 0.15)
        self._last_time = now
        return ret, frame, self._fps

    def release(self) -> None:
        if self.capture is not None:
            self.capture.release()


if __name__ == "__main__":
    # Quick local test (manual): open window and show FPS
    vp = VideoProcessor()
    if not vp.is_opened():
        print("Camera not available")
    else:
        while True:
            ret, frame, fps = vp.read_frame()
            if not ret:
                break
            cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)
            cv2.imshow("video_processor_test", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        vp.release()
        cv2.destroyAllWindows()
