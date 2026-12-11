from django import forms
from .models import Examination
from questions.models import Question
from subjects.models import Subject


class ExaminationForm(forms.ModelForm):

    class Meta:
        model = Examination

        fields = [
            'title',
            'subject',
            'description',
            'instructions',
            'questions',
            'duration',
            'total_marks',
            'start_time',
            'end_time',
            'status',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter examination title',
            }),

            'subject': forms.Select(attrs={
                'class': 'form-select',
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
            }),

            'instructions': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
            }),

            'questions': forms.SelectMultiple(attrs={
                'class': 'form-select',
                'size': 8,
            }),

            'duration': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
            }),

            'total_marks': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
            }),

            'start_time': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={
                    'type': 'datetime-local',
                    'class': 'form-control',
                }
            ),

            'end_time': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={
                    'type': 'datetime-local',
                    'class': 'form-control',
                }
            ),

            'status': forms.Select(attrs={
                'class': 'form-select',
            }),
        }

    def __init__(self, *args, **kwargs):

        allowed_subjects = kwargs.pop('allowed_subjects', None)

        super().__init__(*args, **kwargs)

        if allowed_subjects is not None:

            self.fields['subject'].queryset = allowed_subjects

            self.fields['questions'].queryset = Question.objects.filter(
                subject__in=allowed_subjects
            )

        self.fields['start_time'].input_formats = [
            '%Y-%m-%dT%H:%M'
        ]

        self.fields['end_time'].input_formats = [
            '%Y-%m-%dT%H:%M'
        ]

    def clean(self):

        cleaned_data = super().clean()

        start = cleaned_data.get('start_time')
        end = cleaned_data.get('end_time')
        duration = cleaned_data.get('duration')
        subject = cleaned_data.get('subject')
        questions = cleaned_data.get('questions')
        total_marks = cleaned_data.get('total_marks')

        if start and end and end <= start:
            self.add_error(
                'end_time',
                'End time must be after start time.'
            )

        if duration is not None and duration <= 0:
            self.add_error(
                'duration',
                'Duration must be greater than zero.'
            )

        if total_marks is not None and total_marks <= 0:
            self.add_error(
                'total_marks',
                'Total marks must be greater than zero.'
            )

        if subject and questions is not None:

            invalid_questions = questions.exclude(
                subject=subject
            )

            if invalid_questions.exists():
                self.add_error(
                    'questions',
                    'Please select questions belonging only to the chosen subject.'
                )

        return cleaned_data