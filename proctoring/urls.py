from django.urls import path
from . import views

app_name = 'proctoring'

urlpatterns = [
    path(
        'camera-check/',
        views.camera_check,
        name='camera_check'
    ),

    path(
        'motion-check/',
        views.motion_check,
        name='motion_check'
    ),
    ]