from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone
from django.db.models import Avg

from accounts.models import User
from subjects.models import Subject
from questions.models import Question
from examinations.models import Examination
from results.models import Result


def is_admin(user):
    return user.is_authenticated and user.role == 'ADMIN'


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):

    current_year = timezone.now().year

    # Basic statistics
    total_students = User.objects.filter(
        role='STUDENT'
    ).count()

    total_teachers = User.objects.filter(
        role='TEACHER'
    ).count()

    total_subjects = Subject.objects.count()

    total_questions = Question.objects.count()

    total_exams = Examination.objects.count()

    # Examination status
    published_exams = Examination.objects.filter(
        status='PUBLISHED'
    ).count()

    draft_exams = Examination.objects.filter(
        status='DRAFT'
    ).count()

    # Result statistics
    total_results = Result.objects.count()

    pass_count = Result.objects.filter(
        status='PASS'
    ).count()

    fail_count = Result.objects.filter(
        status='FAIL'
    ).count()

    average_percentage = Result.objects.aggregate(
        average=Avg('percentage')
    )['average'] or 0

    # Monthly examination activity
    monthly_exams = Examination.objects.filter(
        created_at__year=current_year
    )

    monthly_exam_counts = [0] * 12

    for exam in monthly_exams:
        month = timezone.localtime(
            exam.created_at
        ).month

        monthly_exam_counts[month - 1] += 1

    # Recent examinations
    recent_exams = Examination.objects.select_related(
        'subject'
    ).order_by('-created_at')[:5]

    # Recent results
    recent_results = Result.objects.select_related(
        'attempt__student',
        'attempt__examination',
        'attempt__examination__subject'
    ).order_by('-generated_at')[:5]

    # Top-performing students
    top_results = Result.objects.select_related(
        'attempt__student',
        'attempt__examination'
    ).order_by('-percentage')[:5]

    context = {

        # Statistics
        'total_students': total_students,
        'total_teachers': total_teachers,
        'total_subjects': total_subjects,
        'total_questions': total_questions,
        'total_exams': total_exams,

        # Examination status
        'published_exams': published_exams,
        'draft_exams': draft_exams,

        # Results
        'total_results': total_results,
        'pass_count': pass_count,
        'fail_count': fail_count,
        'average_percentage': round(
            average_percentage, 2
        ),

        # Dashboard tables
        'recent_exams': recent_exams,
        'recent_results': recent_results,
        'top_results': top_results,

        # Chart data
        'monthly_exam_counts': monthly_exam_counts,

        'result_chart_data': {
            'passed': pass_count,
            'failed': fail_count,
        },
    }

    return render(
        request,
        'dashboard/admin_dashboard.html',
        context
    )