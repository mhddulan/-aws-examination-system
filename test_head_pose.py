import cv2
from proctoring.head_pose import detect_head_pose

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera not detected!")
    exit()

print("Camera started. Press Q to exit.")

while True:
    ret, frame = camera.read()

    if not ret:
        print("Unable to read camera frame")
        break

    result = detect_head_pose(frame)

    direction = result.get("head_direction", "UNKNOWN")

    cv2.putText(
        frame,
        f"Head: {direction}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    cv2.imshow("AI Head Pose Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()