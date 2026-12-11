from django.db import models
from django.conf import settings


class ProctoringSession(models.Model):

    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('COMPLETED', 'Completed'),
        ('INTERRUPTED', 'Interrupted'),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='proctoring_sessions'
    )

    examination = models.ForeignKey(
        'examinations.Examination',
        on_delete=models.CASCADE,
        related_name='proctoring_sessions'
    )

    camera_enabled = models.BooleanField(default=False)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='ACTIVE'
    )

    started_at = models.DateTimeField(auto_now_add=True)

    ended_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.student} - {self.examination}"


class SecurityEvent(models.Model):

    EVENT_CHOICES = [
        ('MOTION', 'Motion Detected'),
        ('FACE_MISSING', 'Face Missing'),
        ('MULTIPLE_FACES', 'Multiple Faces'),
        ('TAB_SWITCH', 'Tab Switching'),
        ('CAMERA_DISCONNECTED', 'Camera Disconnected'),
    ]

    session = models.ForeignKey(
        ProctoringSession,
        on_delete=models.CASCADE,
        related_name='security_events'
    )

    event_type = models.CharField(
        max_length=30,
        choices=EVENT_CHOICES
    )

    description = models.TextField(blank=True)

    evidence = models.FileField(
        upload_to='proctoring/evidence/',
        null=True,
        blank=True
    )

    detected_at = models.DateTimeField(auto_now_add=True)

    reviewed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.event_type} - {self.session.student}"