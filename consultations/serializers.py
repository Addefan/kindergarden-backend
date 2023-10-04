from rest_framework import serializers

from consultations.models import Consultation
from consultations.services import get_specialist_available_times
from staff.models import Specialist


class ConsultationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Consultation
        fields = ("id", "full_name", "phone_number", "email", "child_age", "reason", "specialist",
                  "start_time", "end_time",)


class SpecialistsAvailableTimeSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)
    available_times = serializers.SerializerMethodField("get_available_times", read_only=True)

    def get_available_times(self, obj):
        return get_specialist_available_times(obj.consultations)

    class Meta:
        model = Specialist
        fields = ["id", "first_name", "last_name", "available_times"]
