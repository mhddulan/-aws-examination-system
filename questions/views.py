from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden

from .models import Question
from .forms import QuestionForm
from subjects.models import Subject
from teachers.models import TeacherProfile


def get_accessible_subjects(user):

    if user.role == 'ADMIN':
        return Subject.objects.all()

    if user.role == 'TEACHER':

        try:
            teacher = TeacherProfile.objects.get(
                user=user,
                is_active=True
            )
        except TeacherProfile.DoesNotExist:
            return None

        return teacher.subjects.all()

    return None


@login_required(login_url='/admin/login/')
def question_list(request):

    subjects = get_accessible_subjects(request.user)

    if subjects is None:
        return HttpResponseForbidden("You don't have permission.")

    questions = Question.objects.filter(
        subject__in=subjects
    ).select_related('subject')

    search = request.GET.get('search', '')
    subject_id = request.GET.get('subject', '')

    if search:
        questions = questions.filter(
            question_text__icontains=search
        )

    if subject_id:
        questions = questions.filter(
            subject_id=subject_id
        )

    return render(request, 'questions/question_list.html', {
        'questions': questions,
        'subjects': subjects,
        'search': search,
        'selected_subject': subject_id,
    })


@login_required(login_url='/admin/login/')
def question_add(request):

    subjects = get_accessible_subjects(request.user)

    if subjects is None:
        return HttpResponseForbidden("You don't have permission.")

    form = QuestionForm(request.POST or None)

    # Teachers can select only their assigned subjects.
    form.fields['subject'].queryset = subjects

    if request.method == 'POST' and form.is_valid():

        form.save()

        messages.success(
            request,
            'Question added successfully!'
        )

        return redirect('question_list')

    return render(request, 'questions/question_form.html', {
        'form': form,
        'title': 'Add Question',
    })


@login_required(login_url='/admin/login/')
def question_edit(request, pk):

    subjects = get_accessible_subjects(request.user)

    if subjects is None:
        return HttpResponseForbidden("You don't have permission.")

    question = get_object_or_404(
        Question.objects.filter(subject__in=subjects),
        pk=pk
    )

    form = QuestionForm(
        request.POST or None,
        instance=question
    )

    form.fields['subject'].queryset = subjects

    if request.method == 'POST' and form.is_valid():

        form.save()

        messages.success(
            request,
            'Question updated successfully!'
        )

        return redirect('question_list')

    return render(request, 'questions/question_form.html', {
        'form': form,
        'title': 'Edit Question',
    })


@login_required(login_url='/admin/login/')
def question_delete(request, pk):

    subjects = get_accessible_subjects(request.user)

    if subjects is None:
        return HttpResponseForbidden("You don't have permission.")

    question = get_object_or_404(
        Question.objects.filter(subject__in=subjects),
        pk=pk
    )

    if request.method == 'POST':

        question.delete()

        messages.success(
            request,
            'Question deleted successfully!'
        )

        return redirect('question_list')

    return render(request, 'questions/question_confirm_delete.html', {
        'question': question,
    })