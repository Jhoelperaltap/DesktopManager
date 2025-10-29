"""
URL configuration for accounts app
"""
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    path('login/', views.login, name='login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('signalling-token/', views.issue_signalling_token, name='signalling_token'),
    path('agent-token/', views.issue_agent_token, name='agent_token'),
    path('mfa/setup/', views.setup_mfa, name='mfa_setup'),
    path('mfa/verify/', views.verify_mfa, name='mfa_verify'),
    path('profile/', views.profile, name='profile'),
    path('ratelimit-error/', views.ratelimit_error, name='ratelimit_error'),
    path('turn-credentials/', views.get_turn_credentials, name='turn_credentials'),
]
