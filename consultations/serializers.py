from datetime import timedelta

import pytz
from datetimerange import DateTimeRange
from drf_yasg.utils import swagger_serializer_method
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from consultations.enums import AppointmentType
from consultations.fields import AppointmentJSONField
from consultations.models import Appointment
from consultations.services import SlotsService, CONSULTATION_DURATION_MINUTES
from staff.models import Specialist


class ConsultationSerializer(serializers.ModelSerializer):
    def validate(self, attrs):
        if attrs.get("start_time") >= attrs.get("end_time"):
            raise ValidationError(detail="Время конца консультации должно быть больше времени начала")
        elif attrs.get("end_time") - attrs.get("start_time") != timedelta(minutes=CONSULTATION_DURATION_MINUTES):
            raise ValidationError(detail=f"Длительность консультации должна быть {CONSULTATION_DURATION_MINUTES} минут")

        slots: list[DateTimeRange] = [
            DateTimeRange(
                start_datetime=attrs.get("start_time").astimezone(pytz.utc),
                end_datetime=attrs.get("end_time").astimezone(pytz.utc),
            )
        ]
        slots_service = SlotsService(specialist=attrs.get("specialist"), slots=slots)

        if not slots_service.is_any_slot_free():
            raise ValidationError(detail="Заданное время уже занято")

        return attrs

    def create(self, validated_data: dict):
        validated_data.setdefault("type", AppointmentType.consultation)
        return super(ConsultationSerializer, self).create(validated_data)

    class Meta:
        model = Appointment
        exclude = ("type",)
        extra_kwargs = {"start_time": {"required": True}, "end_time": {"required": True}}


class PrimaryDiagnosticSerializer(serializers.ModelSerializer):
    def create(self, validated_data: dict):
        validated_data.setdefault("type", AppointmentType.diagnostic)
        return super(PrimaryDiagnosticSerializer, self).create(validated_data)

    class Meta:
        model = Appointment
        exclude = ("start_time", "end_time", "type")


class DateGroupedAppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ["id", "type", "start_time"]


class DateGroupedAppointmentsSerializer(serializers.Serializer):
    date = serializers.DateField(read_only=True)
    appointments = serializers.ListField(child=AppointmentJSONField(), read_only=True)


class DateTimeRangeSerializer(serializers.Serializer):
    start = serializers.DateTimeField(read_only=True)
    end = serializers.DateTimeField(read_only=True)


class SlotsGroupedByDaySerializer(serializers.Serializer):
    date = serializers.DateField(read_only=True)
    timeslots = serializers.ListField(child=DateTimeRangeSerializer(), read_only=True)


class SpecialistsConsultationAvailableTimeSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)
    patronymic = serializers.CharField(source="user.patronymic", read_only=True)
    available_times = serializers.SerializerMethodField(source="get_available_times", read_only=True)

    @swagger_serializer_method(serializer_or_field=SlotsGroupedByDaySerializer)
    def get_available_times(self, obj):
        slots_service = SlotsService(specialist=None)
        available_slots = slots_service.get_specialists_consultation_available_slots(
            consultations=obj.consultations.all(),
            holidays=self.context.get("holidays"),
            lessons=obj.lessons.all(),
            events=obj.events.all(),
        )

        return SlotsGroupedByDaySerializer(data=available_slots, many=True).initial_data

    class Meta:
        model = Specialist
        fields = [
            "id",
            "first_name",
            "last_name",
            "patronymic",
            "position",
            "overall_exp_years_count",
            "available_times",
        ]
        extra_kwargs = {"position": {"required": False}}


class SpecialistPrimaryDiagnosticAvailableTimeSerializer(serializers.ModelSerializer):
    available_times = serializers.SerializerMethodField(source="get_available_times", read_only=True)

    @swagger_serializer_method(serializer_or_field=SlotsGroupedByDaySerializer)
    def get_available_times(self, obj):
        slots_service = SlotsService(specialist=None)
        available_slots = slots_service.get_specialists_diagnostic_available_slots(
            consultations=obj.consultations.all(),
            holidays=self.context.get("holidays"),
            lessons=obj.lessons.all(),
            events=obj.events.all(),
        )

        return SlotsGroupedByDaySerializer(data=available_slots, many=True).initial_data

    class Meta:
        model = Specialist
        fields = ["id", "available_times"]
