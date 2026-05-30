"""
URL configuration for projecttool project.
"""
from django.contrib import admin
from django.urls import path, include

from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('app/', include('projects.urls')),
    
    # CHANGE THIS LINE
    path('auth/', include('social_django.urls')),

    # IMPORTANT: Add a catch-all for your main app at the end
    # This makes sure your main app's pages are still the default
    path('', include('projects.urls')), # Or whatever app has your home/login page
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
