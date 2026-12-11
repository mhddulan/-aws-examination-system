from django.urls import path
from . import views

urlpatterns = [
    # Admin examination management
    path('', views.examination_list, name='examination_list'),
    path('add/', views.examination_add, name='examination_add'),
    path('edit/<int:pk>/', views.examination_edit, name='examination_edit'),
    path('delete/<int:pk>/', views.examination_delete, name='examination_delete'),

    # Student examination portal
    path('available/', views.available_exams, name='available_exams'),
    path(
    '<int:pk>/instructions/',
    views.exam_instructions,
    name='exam_instructions'
),

path(
    '<int:pk>/start/',
    views.start_exam,
    name='start_exam'
),
path(
    'attempt/<int:attempt_id>/',
    views.take_exam,
    name='take_exam'
),

path(
    'attempt/<int:attempt_id>/save-answer/',
    views.save_answer,
    name='save_answer'
),
path(
    'attempt/<int:attempt_id>/submit/',
    views.submit_exam,
    name='submit_exam'
),
path('history/', views.exam_history, name='exam_history'),
path(
    '<int:pk>/confirm/',
    views.confirm_exam,
    name='confirm_exam'
),


]