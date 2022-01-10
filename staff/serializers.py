from rest_framework import serializers

from staff.models import Specialist
from users.serializers import UserSerializer


class SpecialistSerializer(serializers.ModelSerializer):
    user = UserSerializer()

    class Meta:
        model = Specialist
        fields = '__all__'
