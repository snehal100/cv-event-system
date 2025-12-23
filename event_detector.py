"""
event_detector.py

Contains MotionDetector class which implements motion detection using frame differencing.
"""
import cv2
import numpy as np
from typing import Tuple


class MotionDetector:
    """Detects motion by comparing consecutive grayscale blurred frames.

    Parameters:
        threshold: number of changed pixels above which an event is triggered
        blur_size: kernel size for Gaussian blur (odd integer)
        threshold_value: binary threshold value (0-255)
    """

    def __init__(self, threshold: int = 5000, blur_size: Tuple[int, int] = (21, 21), threshold_value: int = 25):
        self.threshold = threshold
        self.blur_size = blur_size
        self.threshold_value = threshold_value

    def preprocess(self, frame) -> np.ndarray:
        """Convert frame to grayscale and apply Gaussian blur."""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, self.blur_size, 0)
        return blurred

    def detect(self, prev_frame: np.ndarray, curr_frame: np.ndarray) -> Tuple[bool, int, np.ndarray]:
        """Compare prev and curr (both preprocessed) and return (motion_detected, intensity, thresh_image).

        intensity is the number of non-zero pixels in the thresholded diff image.
        """
        if prev_frame is None or curr_frame is None:
            return False, 0, None

        frame_delta = cv2.absdiff(prev_frame, curr_frame)
        _, thresh = cv2.threshold(frame_delta, self.threshold_value, 255, cv2.THRESH_BINARY)
        # Dilate to fill in holes (make motion regions more prominent)
        thresh = cv2.dilate(thresh, None, iterations=2)
        motion_intensity = int(cv2.countNonZero(thresh))
        motion = motion_intensity > self.threshold
        return motion, motion_intensity, thresh


if __name__ == "__main__":
    print("Run this module from main.py; it provides MotionDetector class.")
