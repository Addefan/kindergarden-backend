from datetime import datetime

import pytz
from datetimerange import DateTimeRange
from django.db.models import Q
from drf_yasg.utils import swagger_serializer_method
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from consultations.models import Consultation
from consultations.services import get_specialist_available_slots, check_intersection, clean_non_available_slots
from management.models import Holiday
from staff.models import Specialist, Event


class ConsultationSerializer(serializers.ModelSerializer):
    def validate(self, attrs):
        slot = DateTimeRange(
            start_datetime=attrs.get("start_time").astimezone(pytz.utc),
            end_datetime=attrs.get("end_time").astimezone(pytz.utc)
        )
        consultations = Consultation.objects.filter(specialist=attrs.get("specialist")).all()
        holidays = Holiday.objects.filter(date__gte=datetime.now(pytz.utc)).all()
        events = Event.objects.filter(
            Q(specialist=attrs.get("specialist")) & Q(started_at__gte=datetime.now(pytz.utc))
        ).all()

        if clean_non_available_slots([slot], consultations, events, holidays):
            raise ValidationError(detail="Given time range is intersecting with existing consultation time")

        return attrs

    class Meta:
        model = Consultation
        fields = ("id", "full_name", "phone_number", "email", "child_age", "reason", "specialist",
                  "start_time", "end_time",)


class DateTimeRangeSerializer(serializers.Serializer):
    start = serializers.DateTimeField()
    end = serializers.DateTimeField()


class SlotsGroupedByDaySerializer(serializers.Serializer):
    date = serializers.DateField()
    timeslots = serializers.ListField(child=DateTimeRangeSerializer())


class SpecialistsAvailableTimeSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)
    available_times = serializers.SerializerMethodField(source="get_available_times", read_only=True)

    @swagger_serializer_method(serializer_or_field=SlotsGroupedByDaySerializer)
    def get_available_times(self, obj):
        available_slots = get_specialist_available_slots(
            consultations=obj.consultations.all(),
            events=obj.events.all(),
            holidays=self.context.get("holidays")
        )

        return SlotsGroupedByDaySerializer(data=available_slots, many=True).initial_data

    class Meta:
        model = Specialist
        fields = ["id", "first_name", "last_name", "available_times"]
