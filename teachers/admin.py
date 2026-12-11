from django.contrib import admin
from .models import TeacherProfile


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):

    list_display = (
        'employee_id',
        'user',
        'department',
        'qualification',
        'is_active',
    )

    list_filter = (
        'department',
        'is_active',
    )

    search_fields = (
        'employee_id',
        'user__username',
        'user__first_name',
        'user__last_name',
    )

    filter_horizontal = ('subjects',)