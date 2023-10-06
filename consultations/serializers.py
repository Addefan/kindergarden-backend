from datetimerange import DateTimeRange
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from consultations.models import Consultation
from consultations.services import get_specialist_available_slots, check_intersection
from staff.models import Specialist


class ConsultationSerializer(serializers.ModelSerializer):
    def validate(self, attrs):
        consultations = Consultation.objects.filter(specialist=attrs.get("specialist")).all()
        consultations_ranges = [DateTimeRange(cons.start_time, cons.end_time) for cons in consultations]
        passed_range = DateTimeRange(start_datetime=attrs.get("start_time"), end_datetime=attrs.get("end_time"))
        if check_intersection(passed_range, consultations_ranges):
            raise ValidationError(detail="Given time range is intersecting with existing consultation time")

        return attrs

    class Meta:
        model = Consultation
        fields = ("id", "full_name", "phone_number", "email", "child_age", "reason", "specialist",
                  "start_time", "end_time",)


class SpecialistsAvailableTimeSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)
    available_times = serializers.SerializerMethodField("get_available_times", read_only=True)

    def get_available_times(self, obj):
        get_specialist_available_slots(
            consultations=obj.consultations.all(),
            events=obj.events.all(),
            holidays=self.context.get("holidays")
        )
        return []

    class Meta:
        model = Specialist
        fields = ["id", "first_name", "last_name", "available_times"]
