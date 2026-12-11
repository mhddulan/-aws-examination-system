from django import forms
from django.contrib.auth import get_user_model
from .models import StudentProfile

User = get_user_model()


class StudentRegistrationForm(forms.ModelForm):

    full_name = forms.CharField(max_length=150)
    email = forms.EmailField()
    username = forms.CharField(max_length=150)

    password = forms.CharField(
        widget=forms.PasswordInput
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput
    )

    class Meta:
        model = StudentProfile
        fields = [
            'register_number',
            'phone',
            'date_of_birth',
            'address',
        ]

        widgets = {
            'date_of_birth': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }

    def clean(self):
        cleaned_data = super().clean()

        if cleaned_data.get('password') != cleaned_data.get('confirm_password'):
            raise forms.ValidationError("Passwords do not match.")

        if User.objects.filter(username=cleaned_data.get('username')).exists():
            raise forms.ValidationError("Username already exists.")

        if User.objects.filter(email=cleaned_data.get('email')).exists():
            raise forms.ValidationError("Email already exists.")

        return cleaned_data