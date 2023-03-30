from django.contrib.auth import get_user_model
from django.core.exceptions import ObjectDoesNotExist
from rest_framework import serializers

from children.models import Child
from kindergarten.models import Group, Course, CourseTimetableEvent
from parents.serializers import ParentSerializer
from users.models import RegistrationCode, AccountConfirm


class CreateUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(max_length=128, write_only=True)
    role = serializers.CharField(read_only=True)
    code = serializers.CharField(write_only=True, max_length=32, required=False,
                                 help_text="Код регистрации специалистов")

    class Meta:
        model = get_user_model()
        fields = ('id', 'first_name', 'last_name', 'patronymic', 'email', 'password', 'role', 'code')

    def create(self, validated_data: dict) -> get_user_model():
        user = super().create(validated_data)
        user.set_password(validated_data['password'])
        user.save(update_fields=('password',))
        return user

    def validate(self, data):
        if data.get('code') is not None:
            try:
                RegistrationCode.objects.get(code=data['code'], used=False)
            except ObjectDoesNotExist:
                raise serializers.ValidationError({'code': 'Incorrect code'})
        return data


class NotNestedGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        exclude = ('specialists',)


class ChildWithGroupSerializer(serializers.ModelSerializer):
    group = NotNestedGroupSerializer()

    class Meta:
        model = Child
        exclude = ('user',)


class UserSerializer(CreateUserSerializer):
    first_name = serializers.CharField(max_length=30, required=True)
    last_name = serializers.CharField(max_length=150, required=True)
    patronymic = serializers.CharField(max_length=150, required=False)
    email = serializers.EmailField(required=True)
    password = serializers.CharField(max_length=128, write_only=True, required=True)

    parent_set = ParentSerializer(read_only=True, many=True)

    class Meta:
        model = get_user_model()
        fields = (
            'id', 'first_name', 'last_name', 'patronymic', 'email', 'password', 'role', 'parent_set',
            'is_email_confirmed')

    def update(self, instance, validated_data) -> get_user_model():
        user: get_user_model() = super().update(instance, validated_data)
        if 'password' in validated_data:
            user.set_password(validated_data.get('password'))
            user.save(update_fields=('password',))
        return user


class NotNestedUserSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(max_length=30, required=True)
    last_name = serializers.CharField(max_length=150, required=True)
    patronymic = serializers.CharField(max_length=150, required=False)
    email = serializers.EmailField(required=True)

    class Meta:
        model = get_user_model()
        fields = (
            'id', 'first_name', 'last_name', 'patronymic', 'email', 'role',
            'is_email_confirmed')


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(max_length=128)


class TokenSerializer(serializers.Serializer):
    token = serializers.CharField()
    user_id = serializers.IntegerField(min_value=0)
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    role = serializers.CharField()


class ConfirmCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccountConfirm
        fields = ('confirm_code',)

    def validate(self, data):
        if data.get('confirm_code') is not None:
            try:
                AccountConfirm.objects.get(confirm_code=data['confirm_code'])
            except ObjectDoesNotExist:
                raise serializers.ValidationError({"confirm_code": "Incorrect code"})
        return data


class ProfileSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    patronymic = serializers.CharField(required=False, allow_blank=True)
    role = serializers.CharField()
    email = serializers.EmailField()

    child_set = ChildWithGroupSerializer(required=False, many=True)


class PasswordSerializer(serializers.Serializer):
    password = serializers.CharField()


class CourseForTimetableSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ['title', 'description', 'start_date', 'finish_date']


class SpecialistTimetableSerializer(serializers.ModelSerializer):
    course = CourseForTimetableSerializer(many=False)

    class Meta:
        model = CourseTimetableEvent
        fields = ['course', 'weekday', 'start_time', 'end_time']
