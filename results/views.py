from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from .models import Result
from django.db.models import Q
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import mm
from teachers.models import TeacherProfile
from django.http import HttpResponseForbidden

from django.db.models import Count, Avg
from accounts.models import User
from examinations.models import Examination, ExamAttempt

@login_required(login_url='student_login')
def student_results(request):

    if request.user.role != 'STUDENT':
        return render(request, '403.html', status=403)

    results = Result.objects.filter(
        attempt__student=request.user
    ).select_related(
        'attempt__examination',
        'attempt__examination__subject'
    ).order_by('-generated_at')

    return render(
        request,
        'results/student_results.html',
        {'results': results}
    )
@login_required(login_url='student_login')
def admin_result_list(request):

    if request.user.role == 'ADMIN':

        results = Result.objects.all()

    elif request.user.role == 'TEACHER':

        try:
            teacher = TeacherProfile.objects.get(
                user=request.user,
                is_active=True
            )
        except TeacherProfile.DoesNotExist:
            return HttpResponseForbidden("Teacher profile not found.")

        assigned_subjects = teacher.subjects.all()

        results = Result.objects.filter(
            attempt__examination__subject__in=assigned_subjects
        )

    else:
        return HttpResponseForbidden("Access denied.")

    results = results.select_related(
        'attempt__student',
        'attempt__examination',
        'attempt__examination__subject'
    ).order_by('-generated_at')

    search = request.GET.get('search', '').strip()

    if search:
        results = results.filter(
            Q(attempt__student__username__icontains=search) |
            Q(attempt__student__first_name__icontains=search) |
            Q(attempt__examination__title__icontains=search)
        )

    context = {
        'results': results,
        'total_results': results.count(),
        'pass_count': results.filter(status='PASS').count(),
        'fail_count': results.filter(status='FAIL').count(),
    }

    return render(
        request,
        'results/admin_result_list.html',
        context
    )
@login_required(login_url='student_login')
def download_result_pdf(request, result_id):

    result = get_object_or_404(
        Result.objects.select_related(
            'attempt__student',
            'attempt__examination',
            'attempt__examination__subject'
        ),
        id=result_id
    )

    # Students can download only their own results.
    # Administrators can download all results.
    if request.user.role == 'STUDENT':

        if result.attempt.student_id != request.user.id:
            return HttpResponseForbidden("Permission denied.")

    elif request.user.role == 'TEACHER':

        try:
            teacher = TeacherProfile.objects.get(
                user=request.user,
                is_active=True
            )
        except TeacherProfile.DoesNotExist:
            return HttpResponseForbidden("Teacher profile not found.")

        if not teacher.subjects.filter(
            id=result.attempt.examination.subject_id
        ).exists():
            return HttpResponseForbidden("Permission denied.")

    elif request.user.role != 'ADMIN':

        return HttpResponseForbidden("Permission denied.")

    response = HttpResponse(content_type='application/pdf')

    response['Content-Disposition'] = (
        f'attachment; filename="exam_result_{result.id}.pdf"'
    )

    pdf = canvas.Canvas(response, pagesize=A4)

    width, height = A4

    # Header
    pdf.setFillColor(colors.HexColor('#172554'))
    pdf.rect(0, height - 45*mm, width, 45*mm, fill=1)

    pdf.setFillColor(colors.white)
    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawCentredString(
        width / 2,
        height - 20*mm,
        "EXAMINATION RESULT"
    )

    pdf.setFont("Helvetica", 11)
    pdf.drawCentredString(
        width / 2,
        height - 30*mm,
        "Online Examination and Result Management System"
    )

    # Student information
    y = height - 65*mm

    student = result.attempt.student
    exam = result.attempt.examination

    pdf.setFillColor(colors.black)
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(25*mm, y, "Student Information")

    y -= 12*mm

    pdf.setFont("Helvetica", 11)

    details = [
        f"Student: {student.get_full_name() or student.username}",
        f"Username: {student.username}",
        f"Examination: {exam.title}",
        f"Subject: {exam.subject.name}",
        f"Submitted: {result.attempt.submitted_at.strftime('%d-%m-%Y %I:%M %p') if result.attempt.submitted_at else 'N/A'}",
    ]

    for detail in details:
        pdf.drawString(25*mm, y, detail)
        y -= 9*mm

    # Result summary
    y -= 8*mm

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(25*mm, y, "Result Summary")

    y -= 14*mm

    result_details = [
        ("Total Questions", result.total_questions),
        ("Attempted Questions", result.attempted_questions),
        ("Correct Answers", result.correct_answers),
        ("Incorrect Answers", result.incorrect_answers),
        ("Unanswered Questions", result.unanswered_questions),
        ("Total Marks", result.total_marks),
        ("Obtained Marks", result.obtained_marks),
        ("Percentage", f"{result.percentage}%"),
    ]

    pdf.setFont("Helvetica", 11)

    for label, value in result_details:
        pdf.drawString(25*mm, y, str(label))
        pdf.drawRightString(width - 25*mm, y, str(value))
        y -= 9*mm

    # Pass / Fail
    y -= 8*mm

    if result.status == 'PASS':
        pdf.setFillColor(colors.green)
    else:
        pdf.setFillColor(colors.red)

    pdf.setFont("Helvetica-Bold", 18)

    pdf.drawCentredString(
        width / 2,
        y,
        f"RESULT: {result.status}"
    )

    # Footer
    pdf.setFillColor(colors.grey)
    pdf.setFont("Helvetica", 9)

    pdf.drawCentredString(
        width / 2,
        15*mm,
        "Computer-generated examination result."
    )

    pdf.save()

    return response
@login_required(login_url='/admin/login/')
def result_analytics(request):

    if request.user.role != 'ADMIN':
        return render(request, '403.html', status=403)

    total_students = User.objects.filter(
        role='STUDENT'
    ).count()

    total_exams = Examination.objects.count()

    total_attempts = ExamAttempt.objects.count()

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

    examination_performance = Examination.objects.annotate(
        result_count=Count('attempts__result'),
        average_score=Avg('attempts__result__percentage')
    ).order_by('-result_count')

    context = {
        'total_students': total_students,
        'total_exams': total_exams,
        'total_attempts': total_attempts,
        'total_results': total_results,
        'pass_count': pass_count,
        'fail_count': fail_count,
        'average_percentage': round(average_percentage, 2),
        'examination_performance': examination_performance,
    }

    return render(
        request,
        'results/result_analytics.html',
        context
    )
@login_required(login_url='student_login')
def teacher_result_dashboard(request):

    if request.user.role != 'TEACHER':
        return HttpResponseForbidden("Teacher access required.")

    try:
        teacher = TeacherProfile.objects.get(
            user=request.user,
            is_active=True
        )
    except TeacherProfile.DoesNotExist:
        return HttpResponseForbidden("Teacher profile not found.")

    assigned_subjects = teacher.subjects.all()

    results = Result.objects.filter(
        attempt__examination__subject__in=assigned_subjects
    ).select_related(
        'attempt__student',
        'attempt__examination',
        'attempt__examination__subject'
    ).order_by('-generated_at')

    total_results = results.count()
    pass_count = results.filter(status='PASS').count()
    fail_count = results.filter(status='FAIL').count()

    average_percentage = results.aggregate(
        average=Avg('percentage')
    )['average'] or 0

    examination_performance = Examination.objects.filter(
        subject__in=assigned_subjects
    ).annotate(
        result_count=Count('attempts__result'),
        average_score=Avg('attempts__result__percentage')
    ).order_by('-result_count')

    context = {
        'teacher': teacher,
        'results': results[:20],
        'total_results': total_results,
        'pass_count': pass_count,
        'fail_count': fail_count,
        'average_percentage': round(average_percentage, 2),
        'examination_performance': examination_performance,
    }

    return render(
        request,
        'results/teacher_result_dashboard.html',
        context
    )
@login_required(login_url='student_login')
def student_result_detail(request, result_id):

    result = get_object_or_404(
        Result.objects.select_related(
            'attempt__student',
            'attempt__examination',
            'attempt__examination__subject'
        ),
        id=result_id,
        attempt__student=request.user
    )

    if request.user.role != 'STUDENT':
        return HttpResponseForbidden("Access denied.")

    return render(
        request,
        'results/student_result_detail.html',
        {'result': result}
    )