from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from examinations.models import Examination
from accounts.models import User
from .models import TeacherProfile
from .forms import TeacherForm
from django.http import HttpResponseForbidden

@login_required(login_url='/admin/login/')
def teacher_list(request):

    if request.user.role != 'ADMIN':
        return render(request, '403.html', status=403)

    teachers = TeacherProfile.objects.select_related(
        'user'
    ).prefetch_related(
        'subjects'
    ).order_by('employee_id')

    return render(
        request,
        'teachers/teacher_list.html',
        {'teachers': teachers}
    )


@login_required(login_url='/admin/login/')
def teacher_add(request):

    if request.user.role != 'ADMIN':
        return render(request, '403.html', status=403)

    form = TeacherForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        form.save()

        messages.success(request, 'Teacher created successfully.')
        return redirect('teacher_list')

    return render(
        request,
        'teachers/teacher_form.html',
        {'form': form, 'title': 'Add Teacher'}
    )


@login_required(login_url='/admin/login/')
def teacher_edit(request, pk):

    if request.user.role != 'ADMIN':
        return render(request, '403.html', status=403)

    teacher = get_object_or_404(TeacherProfile, pk=pk)

    form = TeacherForm(
        request.POST or None,
        instance=teacher
    )

    if request.method == 'POST' and form.is_valid():
        form.save()

        messages.success(request, 'Teacher updated successfully.')
        return redirect('teacher_list')

    return render(
        request,
        'teachers/teacher_form.html',
        {'form': form, 'title': 'Edit Teacher'}
    )


@login_required(login_url='/admin/login/')
def teacher_toggle_status(request, pk):

    if request.user.role != 'ADMIN':
        return render(request, '403.html', status=403)

    if request.method == 'POST':

        teacher = get_object_or_404(TeacherProfile, pk=pk)

        teacher.is_active = not teacher.is_active
        teacher.user.is_active = teacher.is_active

        teacher.save()
        teacher.user.save(update_fields=['is_active'])

        messages.success(
            request,
            'Teacher account status updated.'
        )

    return redirect('teacher_list')
@login_required(login_url='/admin/login/')
def teacher_dashboard(request):

    if request.user.role != 'TEACHER':
        return HttpResponseForbidden(
        "403 - Access Denied. Teacher account required."
    )

    teacher = get_object_or_404(
        TeacherProfile,
        user=request.user,
        is_active=True
    )

    assigned_subjects = teacher.subjects.all()

    total_subjects = assigned_subjects.count()

    total_questions = sum(
        subject.questions.count()
        for subject in assigned_subjects
    )

    total_exams = Examination.objects.filter(
        subject__in=assigned_subjects
    ).count()

    published_exams = Examination.objects.filter(
        subject__in=assigned_subjects,
        status='PUBLISHED'
    ).count()

    context = {
        'teacher': teacher,
        'assigned_subjects': assigned_subjects,
        'total_subjects': total_subjects,
        'total_questions': total_questions,
        'total_exams': total_exams,
        'published_exams': published_exams,
    }

    return render(
        request,
        'teachers/teacher_dashboard.html',
        context
    )
@login_required
def teacher_profile(request):

    if request.user.role != 'TEACHER':
        return HttpResponseForbidden("Access denied")

    profile = request.user.teacher_profile

    return render(request, 'accounts/profile.html', {
        'profile': profile,
        'profile_type': 'TEACHER',
    })
