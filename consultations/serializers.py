from abc import abstractmethod
from collections import defaultdict
from datetime import timedelta
from functools import wraps
from typing import Callable

import pytz
from datetimerange import DateTimeRange
from drf_yasg.utils import swagger_serializer_method
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from consultations.enums import AppointmentType
from consultations.models import Appointment
from consultations.services import SlotsService, CONSULTATION_DURATION_MINUTES
from staff.models import Specialist


class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = "__all__"


class AppointmentBaseInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ["id", "full_name", "specialist", "start_time", "end_time", "type"]


class AppointmentValidationMixin:
    def validate(self, attrs):
        if attrs.get("start_time") >= attrs.get("end_time"):
            raise ValidationError(detail="Время конца записи должно быть больше времени начала")
        elif attrs.get("end_time") - attrs.get("start_time") != timedelta(minutes=CONSULTATION_DURATION_MINUTES):
            raise ValidationError(detail=f"Длительность записи должна быть {CONSULTATION_DURATION_MINUTES} минут")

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


class ConsultationCreatingSerializer(AppointmentValidationMixin, serializers.ModelSerializer):
    def create(self, validated_data: dict):
        validated_data.setdefault("type", AppointmentType.consultation)
        return super(ConsultationCreatingSerializer, self).create(validated_data)

    class Meta:
        model = Appointment
        exclude = ("type", "diagnosis", "comment")
        extra_kwargs = {
            "start_time": {"required": True},
            "end_time": {"required": True},
            "specialist": {"required": True},
        }


class ConsultationUpdatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        exclude = ("type", "start_time", "end_time")


class PrimaryDiagnosticCreatingSerializer(serializers.ModelSerializer):
    def create(self, validated_data: dict):
        validated_data.setdefault("type", AppointmentType.diagnostic)
        return super(PrimaryDiagnosticCreatingSerializer, self).create(validated_data)

    class Meta:
        model = Appointment
        exclude = ("type", "start_time", "end_time", "diagnosis", "comment")


class PrimaryDiagnosticUpdatingSerializer(AppointmentValidationMixin, serializers.ModelSerializer):
    class Meta:
        model = Appointment
        exclude = ("type",)


class DateTimeRangeSerializer(serializers.Serializer):
    start = serializers.DateTimeField(read_only=True)
    end = serializers.DateTimeField(read_only=True)


class SlotsGroupedByDaySerializer(serializers.Serializer):
    date = serializers.DateField(read_only=True)
    timeslots = serializers.ListField(child=DateTimeRangeSerializer(), read_only=True)


class AvailableTimesGettingMixin:
    @abstractmethod
    def get_slots_getting_method(self) -> Callable:
        pass

    @swagger_serializer_method(serializer_or_field=SlotsGroupedByDaySerializer)
    def get_available_times(self, obj):
        available_slots = self.get_slots_getting_method()(
            consultations=obj.consultations.all(),
            holidays=self.context.get("holidays"),
            lessons=obj.lessons.all(),
            events=obj.events.all(),
        )

        return SlotsGroupedByDaySerializer(data=available_slots, many=True).initial_data


class SpecialistsConsultationAvailableTimesSerializer(AvailableTimesGettingMixin, serializers.ModelSerializer):
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)
    patronymic = serializers.CharField(source="user.patronymic", read_only=True)
    available_times = serializers.SerializerMethodField(source="get_available_times", read_only=True)

    def get_slots_getting_method(self) -> Callable:
        slots_service = SlotsService()
        return slots_service.get_specialists_consultation_available_slots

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


class SpecialistPrimaryDiagnosticAvailableTimesSerializer(AvailableTimesGettingMixin, serializers.ModelSerializer):
    available_times = serializers.SerializerMethodField(source="get_available_times", read_only=True)

    def get_slots_getting_method(self) -> Callable:
        slots_service = SlotsService()
        return slots_service.get_specialists_diagnostic_available_slots

    class Meta:
        model = Specialist
        fields = ["id", "available_times"]


class ConsultationsPrimaryDiagnosticAnalyticsSerializer(serializers.Serializer):
    completed = serializers.SerializerMethodField()
    diagnoses = serializers.SerializerMethodField()
    ages = serializers.SerializerMethodField()

    @staticmethod
    def aggregate(default_fabric):
        def decorator(func):
            @wraps(func)
            def wrapper(self, obj):
                result = defaultdict(default_fabric)

                for row in obj:
                    func(self, (row, result))

                return result

            return wrapper

        return decorator

    @aggregate(int)
    def get_completed(self, obj):
        row, result = obj
        result[row["type"]] += row["count"]

    @aggregate(lambda: defaultdict(int))
    def get_diagnoses(self, obj):
        row, result = obj
        result[row["type"]][row["diagnosis"]] += row["count"]

    @aggregate(dict)
    def get_ages(self, obj):
        row, result = obj
        result[row["diagnosis"]][row["child_age"]] = row["count"]
