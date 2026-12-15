from django.db import models
from subjects.models import Subject
from questions.models import Question
from django.conf import settings

class Examination(models.Model):

    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('PUBLISHED', 'Published'),
        ('COMPLETED', 'Completed'),
    ]

    title = models.CharField(max_length=200)

    subject = models.ForeignKey(
        Subject,
        on_delete=models.PROTECT,
        related_name='examinations'
    )

    description = models.TextField(blank=True)

    instructions = models.TextField(blank=True)
    instruction_attachment = models.FileField(
    upload_to='examinations/instructions/',
    blank=True,
    null=True
    )

    questions = models.ManyToManyField(
        Question,
        related_name='examinations'
    )

    duration = models.PositiveIntegerField(
        help_text='Duration in minutes'
    )

    total_marks = models.PositiveIntegerField(default=0)

    start_time = models.DateTimeField()

    end_time = models.DateTimeField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='DRAFT'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']
class ExamAttempt(models.Model):

    STATUS_CHOICES = [
        ('IN_PROGRESS', 'In Progress'),
        ('SUBMITTED', 'Submitted'),
    ]

    SUBMISSION_REASON_CHOICES = [
        ('NORMAL', 'Normal Submission'),
        ('TAB_SWITCH', 'Tab Switching'),
        ('BROWSER_BACK', 'Browser Back Navigation'),
        ('TIME_EXPIRED', 'Time Expired'),
        ('ADMIN', 'Admin Submission'),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='exam_attempts'
    )

    examination = models.ForeignKey(
        Examination,
        on_delete=models.CASCADE,
        related_name='attempts'
    )

    started_at = models.DateTimeField(auto_now_add=True)

    submitted_at = models.DateTimeField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='IN_PROGRESS'
    )

    submission_reason = models.CharField(
        max_length=20,
        choices=SUBMISSION_REASON_CHOICES,
        default='NORMAL'
    )

    violation_count = models.PositiveIntegerField(default=0)

    score = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0
    )

    class Meta:
        ordering = ['-started_at']
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'examination'],
                name='unique_student_exam_attempt'
            )
        ]

    def __str__(self):
        return f"{self.student.username} - {self.examination.title}"
class ExamAnswer(models.Model):

    OPTION_CHOICES = [
        ('A', 'Option A'),
        ('B', 'Option B'),
        ('C', 'Option C'),
        ('D', 'Option D'),
    ]

    attempt = models.ForeignKey(
        ExamAttempt,
        on_delete=models.CASCADE,
        related_name='answers'
    )

    question = models.ForeignKey(
        'questions.Question',
        on_delete=models.PROTECT,
        related_name='student_answers'
    )

    selected_option = models.CharField(
        max_length=1,
        choices=OPTION_CHOICES,
        blank=True,
        default=''
    )

    answered_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['attempt', 'question'],
                name='unique_attempt_question_answer'
            )
        ]

    def __str__(self):
        return f"{self.attempt.student.username} - Question {self.question.id}"

class ExamConfirmation(models.Model):

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='exam_confirmations'
    )

    examination = models.ForeignKey(
        Examination,
        on_delete=models.CASCADE,
        related_name='confirmations'
    )

    confirmed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-confirmed_at']

        constraints = [
            models.UniqueConstraint(
                fields=['student', 'examination'],
                name='unique_student_exam_confirmation'
            )
        ]

    def __str__(self):
        return f"{self.student.username} - {self.examination.title}"