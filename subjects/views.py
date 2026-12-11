
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden

from .models import Subject
from .forms import SubjectForm
from teachers.models import TeacherProfile


@login_required
def subject_list(request):

    if request.user.role not in ['ADMIN', 'TEACHER']:
        return render(request, '403.html', status=403)

    if request.user.role == 'ADMIN':
        subjects = Subject.objects.all()

    else:
        teacher = get_object_or_404(
            TeacherProfile,
            user=request.user,
            is_active=True
        )
        subjects = teacher.subjects.all()

    search = request.GET.get('search', '').strip()

    if search:
        subjects = subjects.filter(
            name__icontains=search
        ) | subjects.filter(
            subject_code__icontains=search
        )

    return render(request, 'subjects/subject_list.html', {
        'subjects': subjects.distinct(),
        'search': search,
        'is_admin': request.user.role == 'ADMIN',
    })


@login_required
def subject_detail(request, pk):

    if request.user.role not in ['ADMIN', 'TEACHER']:
        return render(request, '403.html', status=403)

    subject = get_object_or_404(Subject, pk=pk)

    if request.user.role == 'TEACHER':
        teacher = get_object_or_404(
            TeacherProfile,
            user=request.user,
            is_active=True
        )

        if not teacher.subjects.filter(pk=subject.pk).exists():
            return HttpResponseForbidden(
                "You are not assigned to this subject."
            )

    return render(request, 'subjects/subject_detail.html', {
        'subject': subject,
    })


@login_required
def subject_add(request):

    if request.user.role != 'ADMIN':
        return render(request, '403.html', status=403)

    if request.method == 'POST':
        form = SubjectForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Subject added successfully!')
            return redirect('subject_list')

    else:
        form = SubjectForm()

    return render(request, 'subjects/subject_form.html', {
        'form': form,
        'title': 'Add Subject',
    })


@login_required
def subject_edit(request, pk):

    if request.user.role != 'ADMIN':
        return render(request, '403.html', status=403)

    subject = get_object_or_404(Subject, pk=pk)

    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject)

        if form.is_valid():
            form.save()
            messages.success(request, 'Subject updated successfully!')
            return redirect('subject_list')

    else:
        form = SubjectForm(instance=subject)

    return render(request, 'subjects/subject_form.html', {
        'form': form,
        'title': 'Edit Subject',
    })


@login_required
def subject_delete(request, pk):

    if request.user.role != 'ADMIN':
        return render(request, '403.html', status=403)

    subject = get_object_or_404(Subject, pk=pk)

    if request.method == 'POST':
        subject.delete()
        messages.success(request, 'Subject deleted successfully!')
        return redirect('subject_list')

    return render(request, 'subjects/subject_confirm_delete.html', {
        'subject': subject,
    })
@login_required
def subject_detail(request, pk):

    if request.user.role not in ['ADMIN', 'TEACHER']:
        return render(request, '403.html', status=403)

    subject = get_object_or_404(Subject, pk=pk)

    if request.user.role == 'TEACHER':
        teacher = get_object_or_404(
            TeacherProfile,
            user=request.user,
            is_active=True
        )

        if not teacher.subjects.filter(pk=subject.pk).exists():
            return HttpResponseForbidden(
                "You are not assigned to this subject."
            )

    return render(request, 'subjects/subject_detail.html', {
        'subject': subject,
    })