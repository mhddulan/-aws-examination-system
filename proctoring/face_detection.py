import cv2


# Load Haar Cascade face detection model
face_detector = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    'haarcascade_frontalface_default.xml'
)

if face_detector.empty():
    raise RuntimeError("Unable to load face detection model")


def detect_faces(image):

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    faces = face_detector.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(40, 40)
    )

    face_count = len(faces)

    if face_count == 0:
        status = "FACE_MISSING"

    elif face_count > 1:
        status = "MULTIPLE_FACES"

    else:
        status = "NORMAL"

    return {
        "face_count": face_count,
        "face_status": status
    }