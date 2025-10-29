"""
Main URL configuration
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path('api/agents/', include('agents.urls')),
    path('api/sessions/', include('sessions.urls')),
    path('api/sso/', include('auth.urls')),
]
