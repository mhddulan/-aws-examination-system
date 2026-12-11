from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import transaction
from .forms import StudentRegistrationForm
from accounts.models import User
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import StudentProfile
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.http import HttpResponseForbidden
from django.utils import timezone
from examinations.models import Examination, ExamAttempt
from results.models import Result
from django.shortcuts import get_object_or_404
@login_required
@login_required
def student_register(request):

    if request.user.role not in ['ADMIN', 'TEACHER']:
        return render(request, '403.html', status=403)

    if request.method == 'POST':

        form = StudentRegistrationForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                user = User.objects.create_user(
                    username=form.cleaned_data['username'],
                    email=form.cleaned_data['email'],
                    first_name=form.cleaned_data['full_name'],
                    password=form.cleaned_data['password'],
                    role='STUDENT'
                )

                student = form.save(commit=False)
                student.user = user
                student.created_by = request.user
                student.save()

            messages.success(
                request,
                "Student created successfully."
            )

            return redirect('student_list')

    else:
        form = StudentRegistrationForm()

    return render(
        request,
        'students/register.html',
        {
            'form': form,
            'title': 'Add Student'
        }
    )

@login_required
def student_list(request):

    if request.user.role not in ['ADMIN', 'TEACHER']:
        return render(request, '403.html', status=403)

    students = StudentProfile.objects.select_related(
        'user', 'created_by'
    )

    # Admin can view all students
    if request.user.role == 'ADMIN':
        pass

    # Teacher can view only students created by them
    elif request.user.role == 'TEACHER':
        students = students.filter(created_by=request.user)

    search = request.GET.get('search', '').strip()

    if search:
        from django.db.models import Q

        students = students.filter(
            Q(user__username__icontains=search) |
            Q(user__first_name__icontains=search) |
            Q(register_number__icontains=search)
        )

    students = students.order_by('-created_at')

    return render(
        request,
        'students/student_list.html',
        {
            'students': students,
            'search': search,
        }
    )
@login_required
def student_list(request):

    if request.user.role not in ['ADMIN', 'TEACHER']:
        return render(request, '403.html', status=403)

    students = StudentProfile.objects.select_related(
        'user', 'created_by'
    ).all()

    search = request.GET.get('search', '').strip()

    if search:
        from django.db.models import Q

        students = students.filter(
            Q(user__username__icontains=search) |
            Q(user__first_name__icontains=search) |
            Q(register_number__icontains=search)
        )

    return render(request, 'students/student_list.html', {
        'students': students.order_by('-created_at'),
        'search': search,
    })

@login_required
def student_list(request):

    if request.user.role not in ['ADMIN', 'TEACHER']:
        return render(request, '403.html', status=403)

    students = StudentProfile.objects.select_related(
        'user', 'created_by'
    ).all()

    search = request.GET.get('search', '').strip()

    if search:
        from django.db.models import Q

        students = students.filter(
            Q(user__username__icontains=search) |
            Q(user__first_name__icontains=search) |
            Q(register_number__icontains=search)
        )

    total_count = StudentProfile.objects.count()

    active_count = StudentProfile.objects.filter(
        user__is_active=True
    ).count()

    inactive_count = total_count - active_count

    return render(request, 'students/student_list.html', {
        'students': students.order_by('-created_at'),
        'search': search,
        'total_count': total_count,
        'active_count': active_count,
        'inactive_count': inactive_count,
    })

@login_required
def student_detail(request, pk):

    if request.user.role not in ['ADMIN', 'TEACHER']:
        return render(request, '403.html', status=403)

    student = get_object_or_404(
        StudentProfile.objects.select_related('user', 'created_by'),
        pk=pk
    )

    return render(
        request,
        'students/student_detail.html',
        {'student': student}
    )
@login_required
@login_required(login_url='student_login')
def student_dashboard(request):

    if request.user.role != 'STUDENT':
        return render(request, '403.html', status=403)

    student = request.user
    now = timezone.now()

    # Available examinations
    available_count = Examination.objects.filter(
        status='PUBLISHED',
        end_time__gt=now
    ).count()

    # Completed examinations (manual + automatic submission)
    completed_count = ExamAttempt.objects.filter(
        student=student,
        status='SUBMITTED'
    ).count()

    # Generated results
    result_count = Result.objects.filter(
        attempt__student=student
    ).count()

    context = {
        'student': student,
        'available_count': available_count,
        'completed_count': completed_count,
        'result_count': result_count,
    }

    return render(
        request,
        'students/student_dashboard.html',
        context
    )
@login_required
def student_profile(request):

    if request.user.role != 'STUDENT':
        return HttpResponseForbidden("Access denied")

    profile = request.user.student_profile

    return render(request, 'accounts/profile.html', {
        'profile': profile,
        'profile_type': 'STUDENT',
    })
