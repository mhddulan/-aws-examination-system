from django.contrib import admin
from .models import Question


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'subject',
        'question_text',
        'correct_option',
        'marks',
        'negative_marks',
        'is_active',
    )

    list_filter = (
        'subject',
        'is_active',
        'correct_option',
    )

    search_fields = (
        'question_text',
        'subject__name',
    )