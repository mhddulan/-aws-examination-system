import cv2
import numpy as np

# Background motion detector
background_detector = cv2.createBackgroundSubtractorMOG2(
    history=200,
    varThreshold=40,
    detectShadows=False
)


def detect_motion(image):

    # Convert image to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Apply Gaussian blur
    blurred = cv2.GaussianBlur(gray, (21, 21), 0)

    # Detect foreground
    mask = background_detector.apply(blurred)

    # Remove noise
    _, mask = cv2.threshold(
        mask, 200, 255, cv2.THRESH_BINARY
    )

    # Find contours
    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    motion_detected = False
    motion_area = 0

    for contour in contours:

        area = cv2.contourArea(contour)

        if area > 1200:

            motion_detected = True
            motion_area += area

    return {
        "motion_detected": motion_detected,
        "motion_area": int(motion_area)
    }
