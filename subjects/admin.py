from django.contrib import admin
from .models import Subject


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'subject_code',
        'created_at',
    )

    search_fields = ('name', 'subject_code')