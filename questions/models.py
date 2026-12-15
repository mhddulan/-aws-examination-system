from django.db import models
from subjects.models import Subject


class Question(models.Model):

    OPTION_CHOICES = [
        ('A', 'Option A'),
        ('B', 'Option B'),
        ('C', 'Option C'),
        ('D', 'Option D'),
    ]

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='questions'
    )

    question_text = models.TextField()
    question_attachment = models.FileField(
    upload_to='questions/attachments/',
    blank=True,
    null=True
    )

    option_a = models.CharField(max_length=500)
    option_b = models.CharField(max_length=500)
    option_c = models.CharField(max_length=500)
    option_d = models.CharField(max_length=500)

    correct_option = models.CharField(
        max_length=1,
        choices=OPTION_CHOICES
    )

    marks = models.PositiveIntegerField(default=1)

    negative_marks = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.subject.name} - {self.question_text[:50]}"

    class Meta:
        ordering = ['-created_at']