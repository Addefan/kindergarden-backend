from django.contrib.auth import get_user_model
from django.core.exceptions import ObjectDoesNotExist
from rest_framework import serializers

from children.models import Child
from kindergarten.models import Group, Lesson, OrganizedEducationalActivity, EducationalArea
from parents.serializers import ParentSerializer
from users.models import RegistrationCode, AccountConfirm


class CreateUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(max_length=128, write_only=True)
    role = serializers.CharField(read_only=True)
    code = serializers.CharField(
        write_only=True, max_length=32, required=False, help_text="Код регистрации специалистов"
    )

    class Meta:
        model = get_user_model()
        fields = ("id", "first_name", "last_name", "patronymic", "email", "password", "role", "code")

    def create(self, validated_data: dict) -> get_user_model():
        user = super().create(validated_data)
        user.set_password(validated_data["password"])
        user.save(update_fields=("password",))
        return user

    def validate(self, data):
        if data.get("code") is not None:
            try:
                RegistrationCode.objects.get(code=data["code"], used=False)
            except ObjectDoesNotExist:
                raise serializers.ValidationError({"code": "Incorrect code"})
        return data


class NotNestedGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        exclude = ("specialists",)


class ChildWithGroupSerializer(serializers.ModelSerializer):
    group = NotNestedGroupSerializer()

    class Meta:
        model = Child
        exclude = ("user",)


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
            "id",
            "first_name",
            "last_name",
            "patronymic",
            "email",
            "password",
            "role",
            "parent_set",
            "is_email_confirmed",
        )

    def update(self, instance, validated_data) -> get_user_model():
        user: get_user_model() = super().update(instance, validated_data)
        if "password" in validated_data:
            user.set_password(validated_data.get("password"))
            user.save(update_fields=("password",))
        return user


class NotNestedUserSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(max_length=30, required=True)
    last_name = serializers.CharField(max_length=150, required=True)
    patronymic = serializers.CharField(max_length=150, required=False)
    email = serializers.EmailField(required=True)

    class Meta:
        model = get_user_model()
        fields = ("id", "first_name", "last_name", "patronymic", "email", "role", "is_email_confirmed")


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
        fields = ("confirm_code",)

    def validate(self, data):
        if data.get("confirm_code") is not None:
            try:
                AccountConfirm.objects.get(confirm_code=data["confirm_code"])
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


class OrganizedEducationalActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganizedEducationalActivity
        fields = "__all__"


class EducationalAreaSerializer(serializers.ModelSerializer):
    class Meta:
        model = EducationalArea
        fields = "__all__"


class SpecialistTimetableSerializer(serializers.ModelSerializer):
    child = ChildWithGroupSerializer(many=True, required=False)
    group = NotNestedGroupSerializer(many=True, required=False)
    educational_area = EducationalAreaSerializer(many=False, required=False)
    organized_educational_activities = OrganizedEducationalActivitySerializer(many=True, required=False)

    class Meta:
        model = Lesson
        fields = [
            "id",
            "title",
            "description",
            "specialist",
            "is_individual",
            "child",
            "group",
            "start_date",
            "start_time",
            "finish_time",
            "created_at",
            "updated_at",
            "educational_area",
            "organized_educational_activities",
        ]
        extra_kwargs = {field: {"required": False} for field in fields}


class EducationalAreaExportExcelSerializer(serializers.ModelSerializer):
    class Meta:
        model = EducationalArea
        fields = ["title"]


class OrganizedEducationalActivityExportExcelSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganizedEducationalActivity
        fields = ["title", "theme", "purpose", "literature"]


class SpecialistTimetableExportExcelSerializer(serializers.ModelSerializer):
    group_or_child = serializers.SerializerMethodField("get_group_or_child")
    time = serializers.SerializerMethodField("get_time")
    date = serializers.SerializerMethodField("get_date")
    educational_area = EducationalAreaExportExcelSerializer(many=False)
    educational_activities = serializers.SerializerMethodField("get_educational_activities")

    def get_time(self, obj):
        return "c " + obj.start_time.strftime("%H:%M") + " по " + obj.finish_time.strftime("%H:%M")

    def get_date(self, obj):
        return obj.start_date.strftime("%d.%m.%Y")

    def get_group_or_child(self, obj):
        if len(obj.child.all()) > len(obj.group.all()):
            child = obj.child.all()[0]
            return child.last_name or "" + " " + child.first_name or "" + " " + child.patronymic or ""
        groups = obj.group.all()
        if groups:
            return obj.group.all()[0].name
        return ""

    def get_educational_activities(self, obj):
        educational_activities = OrganizedEducationalActivity.objects.filter(lesson=obj).all()
        serializer = OrganizedEducationalActivityExportExcelSerializer(educational_activities, many=True)
        return serializer.data

    class Meta:
        model = Lesson
        fields = ["date", "time", "title", "group_or_child", "educational_area", "educational_activities"]
