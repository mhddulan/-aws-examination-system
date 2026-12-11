from django.db import models
from django.conf import settings
from subjects.models import Subject


class TeacherProfile(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='teacher_profile'
    )

    employee_id = models.CharField(
        max_length=30,
        unique=True
    )

    phone = models.CharField(
        max_length=15,
        blank=True
    )

    qualification = models.CharField(
        max_length=150,
        blank=True
    )

    department = models.CharField(
        max_length=100,
        blank=True
    )

    subjects = models.ManyToManyField(
        Subject,
        blank=True,
        related_name='teachers'
    )

    is_active = models.BooleanField(default=True)

    joined_at = models.DateField(auto_now_add=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.employee_id}"

    class Meta:
        ordering = ['employee_id']