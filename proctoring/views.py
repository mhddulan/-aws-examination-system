from django.shortcuts import render
from django.contrib.auth.decorators import login_required

import cv2
import numpy as np

from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

from .motion_detection import detect_motion
from .face_detection import detect_faces
from .head_pose import detect_head_pose

@login_required
@require_POST
def motion_check(request):

    uploaded_frame = request.FILES.get('frame')

    if not uploaded_frame:
        return JsonResponse({
            'error': 'No camera frame received'
        }, status=400)

    image_bytes = uploaded_frame.read()

    image_array = np.frombuffer(
        image_bytes,
        dtype=np.uint8
    )

    frame = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    if frame is None:
        return JsonResponse({
            'error': 'Invalid image'
        }, status=400)

    result = detect_motion(frame)
    face_result = detect_faces(frame)
    head_result = detect_head_pose(frame)


    result.update(face_result)
    result.update(head_result)

    return JsonResponse(result)
@login_required
def camera_check(request):

    return render(request, 'proctoring/camera_check.html')