from django.contrib import admin
from .models import Result


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):

    list_display = (
        'attempt',
        'total_questions',
        'correct_answers',
        'incorrect_answers',
        'obtained_marks',
        'percentage',
        'status',
        'generated_at',
    )

    list_filter = (
        'status',
        'generated_at',
    )

    search_fields = (
        'attempt__student__username',
        'attempt__examination__title',
    )

    readonly_fields = (
        'generated_at',
        'updated_at',
    )