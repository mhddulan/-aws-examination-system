from django import forms
from django.contrib.auth import get_user_model
from django.db import transaction

from .models import TeacherProfile

User = get_user_model()


class TeacherForm(forms.Form):

    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150, required=False)
    email = forms.EmailField()
    username = forms.CharField(max_length=150)

    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput()
    )

    employee_id = forms.CharField(max_length=30)
    phone = forms.CharField(max_length=15, required=False)
    qualification = forms.CharField(max_length=150, required=False)
    department = forms.CharField(max_length=100, required=False)

    subjects = forms.ModelMultipleChoiceField(
        queryset=None,
        required=False,
        widget=forms.SelectMultiple(attrs={'size': 6})
    )

    def __init__(self, *args, **kwargs):
        self.instance = kwargs.pop('instance', None)
        super().__init__(*args, **kwargs)

        from subjects.models import Subject
        self.fields['subjects'].queryset = Subject.objects.all()

        if self.instance:
            user = self.instance.user

            self.fields['first_name'].initial = user.first_name
            self.fields['last_name'].initial = user.last_name
            self.fields['email'].initial = user.email
            self.fields['username'].initial = user.username

            self.fields['employee_id'].initial = self.instance.employee_id
            self.fields['phone'].initial = self.instance.phone
            self.fields['qualification'].initial = self.instance.qualification
            self.fields['department'].initial = self.instance.department
            self.fields['subjects'].initial = self.instance.subjects.all()

    def clean_username(self):
        username = self.cleaned_data['username']

        users = User.objects.filter(username=username)

        if self.instance:
            users = users.exclude(pk=self.instance.user_id)

        if users.exists():
            raise forms.ValidationError('Username already exists.')

        return username

    def clean_email(self):
        email = self.cleaned_data['email']

        users = User.objects.filter(email__iexact=email)

        if self.instance:
            users = users.exclude(pk=self.instance.user_id)

        if users.exists():
            raise forms.ValidationError('Email already exists.')

        return email

    def clean_employee_id(self):
        employee_id = self.cleaned_data['employee_id']

        profiles = TeacherProfile.objects.filter(
            employee_id=employee_id
        )

        if self.instance:
            profiles = profiles.exclude(pk=self.instance.pk)

        if profiles.exists():
            raise forms.ValidationError('Employee ID already exists.')

        return employee_id

    def clean(self):
        cleaned_data = super().clean()

        if not self.instance and not cleaned_data.get('password'):
            self.add_error('password', 'Password is required for a new teacher.')

        return cleaned_data

    @transaction.atomic
    def save(self):

        data = self.cleaned_data

        if self.instance:
            teacher = self.instance
            user = teacher.user
        else:
            user = User()

        user.first_name = data['first_name']
        user.last_name = data['last_name']
        user.email = data['email']
        user.username = data['username']
        user.role = 'TEACHER'
        user.is_active = True

        if data.get('password'):
            user.set_password(data['password'])

        user.save()

        if not self.instance:
            teacher = TeacherProfile(user=user)

        teacher.employee_id = data['employee_id']
        teacher.phone = data['phone']
        teacher.qualification = data['qualification']
        teacher.department = data['department']

        teacher.save()
        teacher.subjects.set(data['subjects'])

        return teacher