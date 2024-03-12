# Additional serializers module to avoid circular import

from rest_framework import serializers

from children.serializers import ChildSerializer, NotNestedChildSerializer
from kindergarten.models import Group, Course
from staff.serializers import NotNestedSpecialistSerializer


class GroupSerializer(serializers.ModelSerializer):
    child_set = ChildSerializer(many=True, read_only=True)
    specialists = NotNestedSpecialistSerializer(many=True)

    class Meta:
        model = Group
        fields = "__all__"


class GroupSimpleSerializer(serializers.ModelSerializer):
    child_set = ChildSerializer(many=True, read_only=True)

    class Meta:
        model = Group
        fields = "__all__"


class GroupWithChildrenSerializer(serializers.ModelSerializer):
    child_set = NotNestedChildSerializer(many=True, read_only=True)

    class Meta:
        model = Group
        exclude = ("specialists",)


class DashboardGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ["id", "name"]


class CourseSerializer(serializers.ModelSerializer):
    attenders = ChildSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = "__all__"


class NotNestedCourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = "__all__"


class DashboardSerializer(serializers.Serializer):  # only used for schema generation

    class DashboardVisitAndTruancySerializer(serializers.Serializer):
        group = DashboardGroupSerializer()
        current = serializers.IntegerField()
        prev = serializers.IntegerField()
        two_months_before = serializers.IntegerField()

    visits = DashboardVisitAndTruancySerializer(many=True)
    truancies = DashboardVisitAndTruancySerializer(many=True)
