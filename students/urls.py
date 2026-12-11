from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.student_register, name='student_register'),
    path('list/', views.student_list, name='student_list'),

    # Student Details
    path(
        'details/<int:pk>/',
        views.student_detail,
        name='student_detail'
    ),

    path('dashboard/', views.student_dashboard, name='student_dashboard'),
    path('profile/', views.student_profile, name='student_profile'),
]