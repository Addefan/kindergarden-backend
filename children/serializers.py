from rest_framework import serializers

from children.enums import ApplicationStatus
from children.models import Child, Anamnesis, BirthCertificate, MedicalData, Application
from kindergarten.models import Group, GroupVisit
from management.serializers import HolidaySerializer
from users.serializers import UserSerializer, NotNestedUserSerializer


class ChildSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    group = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Child

        fields = "__all__"

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super(ChildSerializer, self).create(validated_data)


class NotNestedChildSerializer(serializers.ModelSerializer):
    user = NotNestedUserSerializer(read_only=True)

    class Meta:
        model = Child
        fields = "__all__"


class NotNestedChildSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Child
        exclude = ("user", "medcomission_scan", "disability_scan", "address_official", "registration_scan", "pmpk")


class ChildRetrieveSerializer(serializers.ModelSerializer):
    group_visits = serializers.IntegerField()
    group_truancies = serializers.IntegerField()
    individual_visits = serializers.IntegerField()
    individual_truancies = serializers.IntegerField()

    class Meta:
        model = Child
        fields = "__all__"


class AnamnesisSerializer(serializers.ModelSerializer):
    class Meta:
        model = Anamnesis
        fields = "__all__"

    def validate(self, data):
        # if not update
        if not self.instance:
            user = self.context["request"].user
            if data["child"].user != user:
                raise serializers.ValidationError({"child": "Не ваш ребенок"})
        return data


class BirthCertificateSerializer(serializers.ModelSerializer):
    class Meta:
        model = BirthCertificate
        fields = "__all__"

    def validate(self, data):
        if not self.instance:
            user = self.context["request"].user
            if data["child"].user != user:
                raise serializers.ValidationError({"child": "Не ваш ребенок"})
        return data


class MedicalDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = MedicalData
        fields = "__all__"

    def validate(self, data):
        if not self.instance:
            user = self.context["request"].user
            if data["child"].user != user:
                raise serializers.ValidationError({"child": "Не ваш ребенок"})
        return data


class ApplicationSerializer(serializers.ModelSerializer):
    status = serializers.CharField(read_only=True)

    class Meta:
        model = Application
        fields = "__all__"

    def validate(self, data):
        user = self.context["request"].user
        if data["child"].user != user:
            raise serializers.ValidationError({"child": "Не ваш ребенок"})
        if Application.objects.filter(child=data["child"], status=ApplicationStatus.ON_APPROVAL).count() > 0:
            raise serializers.ValidationError({"child": "Ребенок уже имеет заявление в обработке"})
        return data


class GroupVisitSearchSerializer(serializers.ModelSerializer):
    reasons = serializers.SerializerMethodField("get_reasons_list", read_only=True)

    def get_reasons_list(self, obj):
        return obj.reasons.split(",") if obj.reasons else None

    class Meta:
        model = GroupVisit
        fields = ["id", "child", "date", "status", "reasons"]


class GroupSearchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = "__all__"


class ChildSearchSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    group = GroupSearchSerializer(read_only=True)
    group_visits = GroupVisitSearchSerializer(read_only=True, many=True)

    class Meta:
        model = Child
        fields = "__all__"


class SearchSerializer(serializers.Serializer):
    children = ChildSearchSerializer(read_only=True, many=True)
    holidays = HolidaySerializer(many=True, read_only=True)


class ChildCountSerializer(serializers.Serializer):
    children_count = serializers.IntegerField(min_value=0)
