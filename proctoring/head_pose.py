import cv2
import mediapipe as mp
import numpy as np
import os


MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "face_landmarker.task"
)

BaseOptions = mp.tasks.BaseOptions
FaceLandmarker = mp.tasks.vision.FaceLandmarker
FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode


options = FaceLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path=MODEL_PATH
    ),
    running_mode=RunningMode.IMAGE,
    num_faces=1
)

face_landmarker = FaceLandmarker.create_from_options(options)


def detect_head_pose(image):

    height, width, _ = image.shape

    rgb_image = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb_image
    )

    results = face_landmarker.detect(mp_image)

    if not results.face_landmarks:
        return {
            "head_pose": "FACE_NOT_DETECTED",
            "head_direction": "UNKNOWN"
        }

    landmarks = results.face_landmarks[0]

    landmark_ids = [1, 152, 33, 263, 61, 291]

    image_points = []

    for landmark_id in landmark_ids:

        landmark = landmarks[landmark_id]

        x = landmark.x * width
        y = landmark.y * height

        image_points.append([x, y])

    image_points = np.array(
        image_points,
        dtype=np.float64
    )

    model_points = np.array([
        (0.0, 0.0, 0.0),
        (0.0, -63.6, -12.5),
        (-43.3, 32.7, -26.0),
        (43.3, 32.7, -26.0),
        (-28.9, -28.9, -24.1),
        (28.9, -28.9, -24.1)
    ], dtype=np.float64)

    focal_length = width

    camera_matrix = np.array([
        [focal_length, 0, width / 2],
        [0, focal_length, height / 2],
        [0, 0, 1]
    ], dtype=np.float64)

    distortion = np.zeros((4, 1))

    success, rotation_vector, translation_vector = cv2.solvePnP(
        model_points,
        image_points,
        camera_matrix,
        distortion,
        flags=cv2.SOLVEPNP_ITERATIVE
    )

    if not success:
        return {
            "head_pose": "UNKNOWN",
            "head_direction": "UNKNOWN"
        }

    rotation_matrix, _ = cv2.Rodrigues(rotation_vector)

    projection_matrix = np.hstack(
        (rotation_matrix, translation_vector)
    )

    _, _, _, _, _, _, angles = cv2.decomposeProjectionMatrix(
        projection_matrix
    )

    pitch = float(angles[0][0])
    yaw = float(angles[1][0])
    roll = float(angles[2][0])

    if yaw < -20:
        direction = "LOOKING_LEFT"

    elif yaw > 20:
        direction = "LOOKING_RIGHT"

    elif pitch < -20:
        direction = "LOOKING_UP"

    elif pitch > 20:
        direction = "LOOKING_DOWN"

    else:
        direction = "LOOKING_STRAIGHT"

    return {
        "head_pose": direction,
        "head_direction": direction,
        "yaw": round(yaw, 2),
        "pitch": round(pitch, 2),
        "roll": round(roll, 2)
    }