from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from results.models import Result


from django.contrib.auth.decorators import login_required
from .models import Examination, ExamAttempt, ExamAnswer, ExamConfirmation
from .forms import ExaminationForm
from results.services import calculate_result
from django.utils import timezone
from django.http import HttpResponseForbidden
from subjects.models import Subject
from teachers.models import TeacherProfile
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db import transaction
from datetime import timedelta
from django.core.mail import send_mail
from django.conf import settings

def is_admin(user):
    return user.is_authenticated and user.role == 'ADMIN'


@login_required
@login_required(login_url='student_login')
def examination_list(request):

    subjects = get_accessible_subjects(request.user)

    if subjects is None:
        return HttpResponseForbidden("Access denied.")

    examinations = Examination.objects.filter(
        subject__in=subjects
    ).select_related('subject').order_by('-created_at')

    return render(request, 'examinations/examination_list.html', {
        'examinations': examinations,
    })


@login_required(login_url='student_login')
def examination_add(request):

    subjects = get_accessible_subjects(request.user)

    if subjects is None:
        return HttpResponseForbidden("Access denied.")

    form = ExaminationForm(
        request.POST or None,
        allowed_subjects=subjects
    )

    if request.method == 'POST' and form.is_valid():

        form.save()

        messages.success(
            request,
            'Examination created successfully!'
        )

        return redirect('examination_list')

    return render(request, 'examinations/examination_form.html', {
        'form': form,
        'title': 'Create Examination',
    })


@login_required(login_url='student_login')
def examination_edit(request, pk):

    subjects = get_accessible_subjects(request.user)

    if subjects is None:
        return HttpResponseForbidden("Access denied.")

    examination = get_object_or_404(
        Examination.objects.filter(subject__in=subjects),
        pk=pk
    )

    form = ExaminationForm(
        request.POST or None,
        instance=examination,
        allowed_subjects=subjects
    )

    if request.method == 'POST' and form.is_valid():

        form.save()

        messages.success(
            request,
            'Examination updated successfully!'
        )

        return redirect('examination_list')

    return render(request, 'examinations/examination_form.html', {
        'form': form,
        'title': 'Edit Examination',
    })


@login_required(login_url='student_login')
def available_exams(request):

    if request.user.role != 'STUDENT':
        return render(request, '403.html', status=403)

    now = timezone.now()

    exams = Examination.objects.filter(
        status='PUBLISHED'
    ).select_related('subject').order_by('-created_at')

    confirmed_ids = set(
        ExamConfirmation.objects.filter(
            student=request.user
        ).values_list('examination_id', flat=True)
    )

    attempts = ExamAttempt.objects.filter(
        student=request.user
    )

    attempt_map = {
        attempt.examination_id: attempt
        for attempt in attempts
    }

    for exam in exams:

        exam.is_confirmed = exam.id in confirmed_ids

        exam.attempt = attempt_map.get(exam.id)

        exam.is_submitted = (
            exam.attempt is not None
            and exam.attempt.status == 'SUBMITTED'
        )

        exam.is_attended = exam.attempt is not None

        exam.is_expired = now >= exam.end_time

        exam.is_active = (
            exam.start_time <= now < exam.end_time
        )

    return render(
        request,
        'examinations/available_exams.html',
        {
            'exams': exams,
            'current_time': now,
        }
    )
@login_required(login_url='student_login')
def exam_instructions(request, pk):

    if request.user.role != 'STUDENT':
        return render(request, '403.html', status=403)

    exam = get_object_or_404(
        Examination,
        pk=pk,
        status='PUBLISHED'
    )

    current_time = timezone.now()

    # 1. Check examination start time
    if current_time < exam.start_time:
        messages.warning(
            request,
            "This examination has not started yet."
        )
        return redirect('available_exams')

    # 2. Check examination end time
    if current_time >= exam.end_time:
        messages.error(
            request,
            "This examination has expired."
        )
        return redirect('available_exams')

    # 3. Check student confirmation
    is_confirmed = ExamConfirmation.objects.filter(
        student=request.user,
        examination=exam
    ).exists()

    if not is_confirmed:
        messages.warning(
            request,
            "Please confirm your participation before starting this examination."
        )
        return redirect('available_exams')

    # 4. Check existing attempt
    attempt = ExamAttempt.objects.filter(
        student=request.user,
        examination=exam
    ).first()

    if attempt and attempt.status == 'SUBMITTED':
        messages.error(
            request,
            "You have already submitted this examination."
        )
        return redirect('available_exams')

    # 5. Display examination instructions
    return render(
        request,
        'examinations/exam_instructions.html',
        {
            'exam': exam,
            'attempt': attempt
        }
    )
@login_required(login_url='student_login')
def start_exam(request, pk):

    if request.user.role != 'STUDENT':
        return render(request, '403.html', status=403)

    if request.method != 'POST':
        return redirect('available_exams')

    exam = get_object_or_404(
        Examination,
        pk=pk,
        status='PUBLISHED'
    )

    now = timezone.now()

    # 1. Check examination schedule
    if now < exam.start_time or now >= exam.end_time:
        messages.error(
            request,
            "This examination is not available now."
        )
        return redirect('available_exams')

    # 2. Check student confirmation
    is_confirmed = ExamConfirmation.objects.filter(
        student=request.user,
        examination=exam
    ).exists()

    if not is_confirmed:
        messages.error(
            request,
            "Please confirm your participation before starting."
        )
        return redirect('available_exams')

    # 3. Check existing attempt
    attempt = ExamAttempt.objects.filter(
        student=request.user,
        examination=exam
    ).first()

    if attempt:

        if attempt.status == 'SUBMITTED':
            messages.error(
                request,
                "You have already submitted this examination."
            )
            return redirect('available_exams')

        # Resume existing attempt
        return redirect(
            'take_exam',
            attempt_id=attempt.id
        )

    # 4. Create new attempt
    attempt = ExamAttempt.objects.create(
        student=request.user,
        examination=exam
    )

    return redirect(
        'take_exam',
        attempt_id=attempt.id
    )
@login_required(login_url='student_login')
def take_exam(request, attempt_id):

    if request.user.role != 'STUDENT':
        return render(request, '403.html', status=403)

    attempt = get_object_or_404(
        ExamAttempt,
        id=attempt_id,
        student=request.user
    )

    if attempt.status != 'IN_PROGRESS':
        return redirect('available_exams')

    exam = attempt.examination

    now = timezone.now()

    deadline = min(
        attempt.started_at + timedelta(minutes=exam.duration),
        exam.end_time
    )

    # Prevent access after the examination deadline
    if now >= deadline:

        attempt.status = 'SUBMITTED'
        attempt.submission_reason = 'TIME_EXPIRED'
        attempt.submitted_at = now
        attempt.save()

        calculate_result(attempt.id)

        messages.warning(
            request,
            "Your examination time has expired. Your answers have been submitted."
        )

        return redirect('available_exams')

    remaining_seconds = max(
        0,
        int((deadline - now).total_seconds())
    )

    questions = exam.questions.all().order_by('id')

    answers = {
        answer.question_id: answer.selected_option
        for answer in attempt.answers.all()
    }

    context = {
        'attempt': attempt,
        'exam': exam,
        'questions': questions,
        'answers': answers,
        'remaining_seconds': remaining_seconds,
    }

    return render(
        request,
        'examinations/take_exam.html',
        context
    )
@login_required(login_url='student_login')
@require_POST
def save_answer(request, attempt_id):

    if request.user.role != 'STUDENT':
        return JsonResponse({
            'success': False,
            'error': 'Permission denied'
        }, status=403)

    with transaction.atomic():

        attempt = get_object_or_404(
            ExamAttempt.objects.select_for_update(),
            id=attempt_id,
            student=request.user
        )

        # Prevent saving after submission
        if attempt.status == 'SUBMITTED':
            return JsonResponse({
                'success': False,
                'error': 'Examination already submitted.'
            }, status=400)

        exam = attempt.examination
        now = timezone.now()

        # Calculate examination deadline
        deadline = min(
            attempt.started_at + timedelta(minutes=exam.duration),
            exam.end_time
        )

        # Automatic submission when time expires
        if now >= deadline:

            attempt.status = 'SUBMITTED'
            attempt.submission_reason = 'TIME_EXPIRED'
            attempt.submitted_at = now
            attempt.save()

            result = calculate_result(attempt.id)

            return JsonResponse({
                'success': True,
                'submitted': True,
                'message': 'Time expired. Examination submitted.',
                'result_id': result.id
            })

        # Get submitted answer
        question_id = request.POST.get('question_id')
        selected_option = request.POST.get('selected_option')

        if not question_id or not selected_option:
            return JsonResponse({
                'success': False,
                'error': 'Question and answer are required.'
            }, status=400)

        selected_option = selected_option.upper()

        if selected_option not in ['A', 'B', 'C', 'D']:
            return JsonResponse({
                'success': False,
                'error': 'Invalid answer option.'
            }, status=400)

        # Ensure question belongs to this examination
        if not exam.questions.filter(id=question_id).exists():
            return JsonResponse({
                'success': False,
                'error': 'Invalid question.'
            }, status=400)

        # Save or update answer
        answer, created = ExamAnswer.objects.update_or_create(
            attempt=attempt,
            question_id=question_id,
            defaults={
                'selected_option': selected_option
            }
        )

    return JsonResponse({
        'success': True,
        'message': 'Answer saved successfully.'
    })
@login_required(login_url='student_login')
@require_POST
def submit_exam(request, attempt_id):

    if request.user.role != 'STUDENT':
        return JsonResponse({
            'success': False,
            'error': 'Permission denied'
        }, status=403)

    with transaction.atomic():

        attempt = get_object_or_404(
            ExamAttempt.objects.select_for_update(),
            id=attempt_id,
            student=request.user
        )

        # Check existing submission
        if attempt.status == 'SUBMITTED':

            result = Result.objects.filter(
                attempt=attempt
            ).first()

            if not result:
                result = calculate_result(attempt.id)

            return JsonResponse({
                'success': True,
                'message': 'Examination already submitted.',
                'already_submitted': True,
                'result_url': f'/results/student/{result.id}/'
            })

        exam = attempt.examination

        reason = request.POST.get('reason', 'NORMAL')

        allowed_reasons = [
            'NORMAL',
            'TAB_SWITCH',
            'BROWSER_BACK',
            'TIME_EXPIRED'
        ]

        if reason not in allowed_reasons:
            reason = 'NORMAL'

        deadline = min(
            attempt.started_at + timedelta(minutes=exam.duration),
            exam.end_time
        )

        now = timezone.now()

        if now >= deadline:
            reason = 'TIME_EXPIRED'

        if reason in ['TAB_SWITCH', 'BROWSER_BACK']:
            attempt.violation_count += 1

        attempt.status = 'SUBMITTED'
        attempt.submission_reason = reason
        attempt.submitted_at = now

        attempt.save()

        # Calculate and save result
        result = calculate_result(attempt.id)

    return JsonResponse({
        'success': True,
        'message': 'Examination submitted successfully.',
        'result_url': f'/results/student/{result.id}/'
    })
def get_accessible_subjects(user):

    if user.role == 'ADMIN':
        return Subject.objects.all()

    if user.role == 'TEACHER':
        try:
            teacher = TeacherProfile.objects.get(
                user=user,
                is_active=True
            )
            return teacher.subjects.all()

        except TeacherProfile.DoesNotExist:
            return Subject.objects.none()

    return None
@login_required(login_url='student_login')
def exam_history(request):
    if request.user.role != 'STUDENT':
        return render(request, '403.html', status=403)

    now = timezone.now()

    exams = list(
        Examination.objects.filter(
            status__in=['PUBLISHED', 'COMPLETED']
        ).select_related('subject').order_by('-start_time')
    )

    confirmed_ids = set(
        ExamConfirmation.objects.filter(
            student=request.user
        ).values_list('examination_id', flat=True)
    )

    attempts = ExamAttempt.objects.filter(
        student=request.user
    ).select_related(
        'examination'
    ).prefetch_related(
        'result'
    )

    attempt_map = {
        attempt.examination_id: attempt
        for attempt in attempts
    }

    categorized_exams = {
        'confirmed': [],
        'attended': [],
        'absent': [],
        'not_confirmed': [],
    }

    for exam in exams:

        exam.is_confirmed = exam.id in confirmed_ids
        exam.attempt = attempt_map.get(exam.id)

        exam.has_attended = exam.attempt is not None

        exam.result = None

        if exam.attempt:
            exam.result = getattr(
                exam.attempt,
                'result',
                None
            )

        if exam.has_attended:
            exam.history_status = 'ATTENDED'
            exam.attempt_status = exam.attempt.get_status_display()

            if exam.result:
                exam.score = exam.result.obtained_marks
                exam.percentage = exam.result.percentage
                exam.result_status = exam.result.get_status_display()
            else:
                exam.score = None
                exam.percentage = None
                exam.result_status = 'Pending'

            categorized_exams['attended'].append(exam)

        elif exam.is_confirmed and now >= exam.end_time:
            exam.history_status = 'ABSENT'
            exam.attempt_status = 'NOT STARTED'
            categorized_exams['absent'].append(exam)

        elif exam.is_confirmed:
            exam.history_status = 'CONFIRMED'
            exam.attempt_status = 'NOT STARTED'
            categorized_exams['confirmed'].append(exam)

        else:
            exam.history_status = 'NOT CONFIRMED'
            exam.attempt_status = 'NOT STARTED'
            categorized_exams['not_confirmed'].append(exam)

    selected_status = request.GET.get('status', 'all')

    if selected_status == 'all':
        filtered_exams = exams
    elif selected_status in categorized_exams:
        filtered_exams = categorized_exams[selected_status]
    else:
        selected_status = 'all'
        filtered_exams = exams

    context = {
        'exams': filtered_exams,
        'selected_status': selected_status,
        'total_count': len(exams),
        'confirmed_count': len(categorized_exams['confirmed']),
        'attended_count': len(categorized_exams['attended']),
        'absent_count': len(categorized_exams['absent']),
        'not_confirmed_count': len(categorized_exams['not_confirmed']),
    }

    return render(
        request,
        'examinations/exam_history.html',
        context
    )
@login_required(login_url='student_login')
@require_POST
def confirm_exam(request, pk):

    if request.user.role != 'STUDENT':
        return render(request, '403.html', status=403)

    exam = get_object_or_404(
        Examination,
        pk=pk,
        status='PUBLISHED'
    )

    confirmation, created = ExamConfirmation.objects.get_or_create(
        student=request.user,
        examination=exam
    )


    if not created:
        messages.info(
            request,
            "You have already confirmed this examination."
        )
        return redirect('available_exams')

    # Send confirmation email
    if request.user.email:
        try:
            send_mail(
                subject=f"Exam Confirmation - {exam.title}",
                message=(
                    f"Hello {request.user.username},\n\n"
                    f"Your participation has been confirmed.\n\n"
                    f"Examination: {exam.title}\n"
                    f"Subject: {exam.subject}\n"
                    f"Date: {exam.start_time.strftime('%d %B %Y')}\n"
                    f"Time: {exam.start_time.strftime('%I:%M %p')}\n\n"
                    "Please log in to the examination portal "
                    "at the scheduled time to attend the exam.\n\n"
                    "Regards,\nExamPortal"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[request.user.email],
                fail_silently=False,
            )

            messages.success(
                request,
                "Participation confirmed! A confirmation email has been sent."
            )

        except Exception:
            messages.warning(
                request,
                "Participation confirmed, but the email could not be sent."
            )
    else:
        messages.warning(
            request,
            "Participation confirmed, but your account has no email address."
        )
    if timezone.now() >= exam.end_time:
        messages.error(
            request,
            "This examination is already closed."
        )
    return redirect('available_exams')

@login_required(login_url='student_login')
def examination_delete(request, pk):

    if request.user.role != 'ADMIN':
        return render(request, '403.html', status=403)

    exam = get_object_or_404(Examination, pk=pk)

    if request.method == 'POST':
        exam.delete()

        messages.success(
            request,
            'Examination deleted successfully.'
        )

        return redirect('examination_list')

    return render(
        request,
        'examinations/examination_confirm_delete.html',
        {'exam': exam}
    )