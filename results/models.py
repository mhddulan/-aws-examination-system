
from django.db import models
from examinations.models import ExamAttempt


class Result(models.Model):

    RESULT_STATUS = [
        ('PASS', 'Pass'),
        ('FAIL', 'Fail'),
    ]

    attempt = models.OneToOneField(
        ExamAttempt,
        on_delete=models.CASCADE,
        related_name='result'
    )

    total_questions = models.PositiveIntegerField(default=0)

    attempted_questions = models.PositiveIntegerField(default=0)

    correct_answers = models.PositiveIntegerField(default=0)

    incorrect_answers = models.PositiveIntegerField(default=0)

    unanswered_questions = models.PositiveIntegerField(default=0)

    total_marks = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0
    )

    obtained_marks = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0
    )

    percentage = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=0
    )

    passing_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=40
    )

    status = models.CharField(
        max_length=10,
        choices=RESULT_STATUS,
        default='FAIL'
    )

    generated_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-generated_at']

    def __str__(self):
        return (
            f"{self.attempt.student.username} - "
            f"{self.attempt.examination.title}"
        )
