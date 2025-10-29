"""
SSO authentication URLs
"""
from django.urls import path, include
from . import views

urlpatterns = [
    # SSO configuration endpoint
    path('config/', views.sso_config, name='sso-config'),
    path('test-ldap/', views.test_ldap_connection, name='test-ldap'),
    
    # SAML URLs
    path('saml/', include('django_saml2_auth.urls')),
    
    # OIDC URLs
    path('oidc/', include('mozilla_django_oidc.urls')),
    
    # Social auth URLs
    path('oauth/', include('social_django.urls', namespace='social')),
]
