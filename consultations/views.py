from datetime import datetime
from itertools import groupby

import pytz
from django.db.models import Prefetch
from rest_framework import viewsets
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from consultations.enums import AppointmentType
from consultations.models import Appointment
from consultations.serializers import (
    ConsultationSerializer,
    SpecialistsAvailableTimeSerializer,
    PrimaryDiagnosticSerializer,
)
from consultations.tasks import send_successful_consultation_creation_mail
from kindergarten.models import Lesson
from management.models import Holiday
from staff.models import Specialist, Event


class AppointmentViewSet(viewsets.ModelViewSet):
    http_method_names = ["get"]
    permission_classes = [AllowAny]

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        result: list[ConsultationSerializer | PrimaryDiagnosticSerializer] = []
        for appointment in queryset:
            result.append(
                ConsultationSerializer(appointment).data
                if appointment.type == AppointmentType.consultation
                else PrimaryDiagnosticSerializer(appointment).data
            )

        return Response(result)

    def get_queryset(self):
        appointments = Appointment.objects.all()
        # appointments_grouped_by_day = groupby(appointments, lambda x: x.start_time.date())
        # print(list(appointments_grouped_by_day))
        return appointments


class ConsultationViewSet(AppointmentViewSet):
    serializer_class = ConsultationSerializer
    http_method_names = ["get", "post"]

    def get_queryset(self):
        return Appointment.objects.filter(type=AppointmentType.consultation)

    def create(self, request, *args, **kwargs):
        response = super(ConsultationViewSet, self).create(request, *args, **kwargs)
        send_successful_consultation_creation_mail.delay(response.data.get("id"))
        return response


class PrimaryDiagnosticViewSet(AppointmentViewSet):
    serializer_class = PrimaryDiagnosticSerializer
    http_method_names = ["get", "post"]

    def get_queryset(self):
        return Appointment.objects.filter(type=AppointmentType.diagnostic)


class SpecialistsAvailableTimeView(ListAPIView):
    serializer_class = SpecialistsAvailableTimeSerializer
    permission_classes = [AllowAny]

    def get_serializer_context(self):
        holidays = Holiday.objects.filter(date__gte=datetime.now(pytz.utc))
        return super().get_serializer_context() | {"holidays": holidays}

    def get_queryset(self):
        queryset = (
            Specialist.objects.filter(is_in_fam_sup_center=True)
            .select_related("user")
            .prefetch_related(
                Prefetch("consultations", queryset=Appointment.objects.filter(start_time__gte=datetime.now(pytz.utc)))
            )
            .prefetch_related(
                Prefetch("events", queryset=Event.objects.filter(started_at__gte=datetime.now(pytz.utc)).all())
            )
            .prefetch_related(
                Prefetch("lessons", queryset=Lesson.objects.filter(start_date__lte=datetime.now(pytz.utc)).all())
            )
            .all()
        )

        return queryset
