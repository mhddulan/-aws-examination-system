from django.urls import path
from . import views

urlpatterns = [
    path('', views.teacher_list, name='teacher_list'),

    path('add/', views.teacher_add, name='teacher_add'),

    path('edit/<int:pk>/', views.teacher_edit, name='teacher_edit'),

    path(
        'toggle-status/<int:pk>/',
        views.teacher_toggle_status,
        name='teacher_toggle_status'
    ),
    path('dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    path('profile/', views.teacher_profile, name='teacher_profile'),
]