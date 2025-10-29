"""
Serializers for user and authentication
"""
from rest_framework import serializers
from .models import User, MFADevice


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 
                  'phone', 'department', 'is_staff', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class MFADeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = MFADevice
        fields = ['id', 'is_active', 'created_at', 'last_used']
        read_only_fields = ['id', 'created_at']
