from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('dashboard.urls')),
    path('accounts/', include('accounts.urls')),
    path('students/', include('students.urls')),
    path('subjects/', include('subjects.urls')),
    path('questions/', include('questions.urls')),
    path('examinations/', include('examinations.urls')),
    path('results/', include('results.urls')),
    path('teachers/', include('teachers.urls')),
    #path('proctoring/', include('proctoring.urls')),
]

# Serve uploaded media files during development
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )