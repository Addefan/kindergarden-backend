from django.contrib.auth import get_user_model
from rest_framework import serializers

from users.models import BaseUser


class CreateUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(max_length=128, write_only=True)
    role = serializers.CharField(read_only=True)

    class Meta:
        model = get_user_model()
        fields = ('id', 'first_name', 'last_name', 'patronymic', 'email', 'password', 'role')

    def create(self, validated_data: dict) -> get_user_model():
        user = super().create(validated_data)
        user.set_password(validated_data['password'])
        user.save(update_fields=('password',))
        return user


class UserSerializer(CreateUserSerializer):
    first_name = serializers.CharField(max_length=30, required=True)
    last_name = serializers.CharField(max_length=150, required=True)
    patronymic = serializers.CharField(max_length=150, required=False)
    email = serializers.EmailField(required=True)
    password = serializers.CharField(max_length=128, write_only=True, required=True)
    code = serializers.CharField(write_only=True, max_length=32, required=True)

    class Meta:
        model = get_user_model()
        fields = ('id', 'first_name', 'last_name', 'patronymic', 'email', 'password', 'role', 'code')

    def update(self, instance, validated_data) -> get_user_model():
        user: get_user_model() = super().update(instance, validated_data)
        if 'password' in validated_data:
            user.set_password(validated_data.get('password'))
            user.save(update_fields=('password',))
        return user


class UserRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ('id', 'role',)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(max_length=128)


class TokenSerializer(serializers.Serializer):
    token = serializers.CharField()
    user_id = serializers.IntegerField(min_value=0)
    first_name = serializers.CharField()
    last_name = serializers.CharField()
