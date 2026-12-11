from django.contrib import admin
from .models import StudentProfile


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'register_number',
        'phone',
        'created_at',
    )

    search_fields = (
        'user__username',
        'user__email',
        'register_number',
        'phone',
    )

    list_filter = ('created_at',)