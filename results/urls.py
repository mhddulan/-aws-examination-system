from django.urls import path
from . import views

urlpatterns = [

    path(
    'admin/',
    views.admin_result_list,
    name='admin_result_list'
),
path(
    'download/<int:result_id>/',
    views.download_result_pdf,
    name='download_result_pdf'
),
path(
    'my-results/',
    views.student_results,
    name='student_results'
),
path(
    'analytics/',
    views.result_analytics,
    name='result_analytics'
),
path(
    'teacher-dashboard/',
    views.teacher_result_dashboard,
    name='teacher_result_dashboard'
),
path(
    'student/<int:result_id>/',
    views.student_result_detail,
    name='student_result'
),
]