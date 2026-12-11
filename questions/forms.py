from django import forms
from .models import Question


class QuestionForm(forms.ModelForm):

    class Meta:
        model = Question

        fields = [
            'subject',
            'question_text',
            'option_a',
            'option_b',
            'option_c',
            'option_d',
            'correct_option',
            'marks',
            'negative_marks',
            'is_active',
        ]

        widgets = {
            'question_text': forms.Textarea(attrs={
                'rows': 3,
                'class': 'form-control',
            }),

            'negative_marks': forms.NumberInput(attrs={
                'step': '0.25',
                'min': '0',
            }),
        }

    def clean_negative_marks(self):
        value = self.cleaned_data['negative_marks']

        if value < 0:
            raise forms.ValidationError(
                "Negative marks cannot be less than zero."
            )

        return value