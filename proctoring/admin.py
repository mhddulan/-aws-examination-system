from django.contrib import admin
from .models import ProctoringSession, SecurityEvent


@admin.register(ProctoringSession)
class ProctoringSessionAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'examination',
        'camera_enabled',
        'status',
        'started_at'
    )

    list_filter = ('status', 'camera_enabled')


@admin.register(SecurityEvent)
class SecurityEventAdmin(admin.ModelAdmin):

    list_display = (
        'session',
        'event_type',
        'detected_at',
        'reviewed'
    )

    list_filter = ('event_type', 'reviewed')