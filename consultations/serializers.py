import pytz
from datetimerange import DateTimeRange
from drf_yasg.utils import swagger_serializer_method
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from consultations.enums import AppointmentType
from consultations.models import Appointment
from consultations.services import get_specialist_available_slots, remove_non_available_slots, get_slots_related_info
from consultations.tasks import send_successful_consultation_creation_mail
from staff.models import Specialist


class ConsultationSerializer(serializers.ModelSerializer):
    def validate(self, attrs):
        if "start_time" in attrs and "end_time" in attrs:
            specialist = attrs.get("specialist")
            consultations, holidays, lessons, events = get_slots_related_info(specialist)

            slots = [DateTimeRange(
                start_datetime=attrs.get("start_time").astimezone(pytz.utc),
                end_datetime=attrs.get("end_time").astimezone(pytz.utc)
            )]
            remove_non_available_slots(slots, consultations, lessons, events, holidays)
            if not slots:
                raise ValidationError(detail="You can't take given timeslot")

        return attrs

    def create(self, validated_data: dict):
        validated_data.setdefault("type", AppointmentType.consultation)
        return super(PrimaryDiagnosticSerializer, self).create(validated_data)

    def update(self, instance, validated_data):
        if "start_time" in validated_data and "end_time" in validated_data:
            send_successful_consultation_creation_mail.delay(instance.id)
        return super().update(instance, validated_data)

    class Meta:
        model = Appointment
        fields = ["id", "full_name", "phone_number", "email", "child_age", "reason", "specialist",
                  "start_time", "end_time"]


class PrimaryDiagnosticSerializer(serializers.ModelSerializer):
    def create(self, validated_data: dict):
        validated_data.setdefault("type", AppointmentType.diagnostic)
        return super(PrimaryDiagnosticSerializer, self).create(validated_data)

    class Meta:
        model = Appointment
        fields = ["id", "full_name", "phone_number", "email", "child_age", "reason", "specialist"]


class DateTimeRangeSerializer(serializers.Serializer):
    start = serializers.DateTimeField()
    end = serializers.DateTimeField()


class SlotsGroupedByDaySerializer(serializers.Serializer):
    date = serializers.DateField()
    timeslots = serializers.ListField(child=DateTimeRangeSerializer())


class SpecialistsAvailableTimeSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)
    patronymic = serializers.CharField(source="user.patronymic")
    available_times = serializers.SerializerMethodField(source="get_available_times", read_only=True)

    @swagger_serializer_method(serializer_or_field=SlotsGroupedByDaySerializer)
    def get_available_times(self, obj):
        available_slots = get_specialist_available_slots(
            consultations=obj.consultations.all(),
            events=obj.events.all(),
            lessons=obj.lessons.all(),
            holidays=self.context.get("holidays")
        )

        return SlotsGroupedByDaySerializer(data=available_slots, many=True).initial_data

    class Meta:
        model = Specialist
        fields = ["id", "first_name", "last_name", "patronymic", "position", "overall_exp_years_count",
                  "available_times"]
