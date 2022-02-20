# Additional serializers module to avoid circular import

from rest_framework import serializers

from children.serializers import ChildSerializer
from kindergarten.models import Group, Course


class GroupSerializer(serializers.ModelSerializer):
    child_set = ChildSerializer(many=True, read_only=True)

    class Meta:
        model = Group
        fields = '__all__'


class DashboardGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = '__all__'


class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = '__all__'
