from django.contrib import admin
from .models import Examination
from .models import ExamAttempt
from .models import ExamAnswer
@admin.register(Examination)
class ExaminationAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'subject',
        'duration',
        'total_marks',
        'start_time',
        'end_time',
        'status',
    )

    list_filter = (
        'status',
        'subject',
    )

    search_fields = (
        'title',
        'subject__name',
    )

    filter_horizontal = ('questions',)
@admin.register(ExamAttempt)
class ExamAttemptAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'examination',
        'started_at',
        'submitted_at',
        'status',
        'submission_reason',
        'violation_count',
        'score',
    )

    list_filter = (
        'status',
        'submission_reason',
    )

    search_fields = (
        'student__username',
        'examination__title',
    )
@admin.register(ExamAnswer)
class ExamAnswerAdmin(admin.ModelAdmin):

    list_display = (
        'attempt',
        'question',
        'selected_option',
        'answered_at',
    )

    list_filter = ('selected_option',)

    search_fields = (
        'attempt__student__username',
        'question__question_text',
    )