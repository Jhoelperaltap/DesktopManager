import pytest
from django.contrib.auth import get_user_model
from accounts.models import MFADevice

User = get_user_model()


@pytest.mark.django_db
class TestUserModel:
    def test_create_user(self):
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        assert user.username == 'testuser'
        assert user.email == 'test@example.com'
        assert user.check_password('testpass123')
        assert not user.is_staff
        assert not user.is_superuser

    def test_create_superuser(self):
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )
        assert admin.is_staff
        assert admin.is_superuser

    def test_user_str(self):
        user = User.objects.create_user(username='testuser', password='pass')
        assert str(user) == 'testuser'


@pytest.mark.django_db
class TestMFADevice:
    def test_create_mfa_device(self):
        user = User.objects.create_user(username='testuser', password='pass')
        mfa = MFADevice.objects.create(
            user=user,
            device_type='totp',
            secret='JBSWY3DPEHPK3PXP'
        )
        assert mfa.user == user
        assert mfa.device_type == 'totp'
        assert not mfa.is_verified

    def test_verify_mfa_device(self):
        user = User.objects.create_user(username='testuser', password='pass')
        mfa = MFADevice.objects.create(
            user=user,
            device_type='totp',
            secret='JBSWY3DPEHPK3PXP'
        )
        mfa.is_verified = True
        mfa.save()
        assert mfa.is_verified
