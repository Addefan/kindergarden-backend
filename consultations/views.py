from datetime import datetime
from itertools import groupby

import pytz
from django.contrib.postgres.aggregates import ArrayAgg
from django.db.models import Prefetch, Count, F, Q
from django.db.models.functions import JSONObject
from rest_framework import viewsets, filters
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from consultations.enums import AppointmentType
from consultations.filters import AppointmentsSpecialistFilter
from consultations.models import Appointment
from consultations.serializers import (
    ConsultationSerializer,
    SpecialistsConsultationAvailableTimesSerializer,
    PrimaryDiagnosticSerializer,
    DateGroupedAppointmentsSerializer,
    SpecialistPrimaryDiagnosticAvailableTimesSerializer,
)
from consultations.tasks import send_successful_consultation_creation_mail
from core.defaults.permissions import IsSpecialist
from kindergarten.models import Lesson
from management.models import Holiday
from staff.models import Specialist, Event


class DateGroupedAppointmentsView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = DateGroupedAppointmentsSerializer
    filter_backends = [AppointmentsSpecialistFilter]

    def get_queryset(self):
        return (
            Appointment.objects.filter(start_time__isnull=False)
            .annotate(date=F("start_time__date"))
            .annotate(json_data=JSONObject(id="id", specialist="specialist", type="type", start_time="start_time"))
            .values("date")
            .annotate(appointments=ArrayAgg("json_data"))
        )


class ConsultationViewSet(viewsets.ModelViewSet):
    permission_classes = [AllowAny]
    serializer_class = ConsultationSerializer
    http_method_names = ["get", "post"]

    def get_queryset(self):
        return Appointment.objects.filter(type=AppointmentType.consultation)

    def create(self, request, *args, **kwargs):
        response = super(ConsultationViewSet, self).create(request, *args, **kwargs)
        send_successful_consultation_creation_mail.delay(response.data.get("id"))
        return response


class PrimaryDiagnosticViewSet(viewsets.ModelViewSet):
    permission_classes = [AllowAny]
    serializer_class = PrimaryDiagnosticSerializer
    http_method_names = ["get", "post"]

    def get_queryset(self):
        return Appointment.objects.filter(type=AppointmentType.diagnostic)


class AvailableTimesContextMixin:
    def get_serializer_context(self):
        holidays = Holiday.objects.filter(date__gte=datetime.now(pytz.utc))
        return super().get_serializer_context() | {"holidays": holidays}


class SpecialistsConsultationAvailableTimesView(AvailableTimesContextMixin, ListAPIView):
    serializer_class = SpecialistsConsultationAvailableTimesSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return (
            Specialist.objects.filter(is_in_fam_sup_center=True)
            .select_related("user")
            .prefetch_related(
                Prefetch("consultations", queryset=Appointment.objects.filter(start_time__gte=datetime.now(pytz.utc)))
            )
            .prefetch_related(Prefetch("events", queryset=Event.objects.filter(started_at__gte=datetime.now(pytz.utc))))
            .prefetch_related(
                Prefetch("lessons", queryset=Lesson.objects.filter(start_date__lte=datetime.now(pytz.utc)))
            )
        )


class SpecialistsPrimaryDiagnosticAvailableTimesView(AvailableTimesContextMixin, RetrieveAPIView):
    serializer_class = SpecialistPrimaryDiagnosticAvailableTimesSerializer
    permission_classes = [IsSpecialist]

    def get_queryset(self):
        return (
            Specialist.objects.filter(Q(is_in_fam_sup_center=True) & Q(id=self.kwargs.get("pk")))
            .select_related("user")
            .prefetch_related(
                Prefetch("consultations", queryset=Appointment.objects.filter(start_time__gte=datetime.now(pytz.utc)))
            )
            .prefetch_related(Prefetch("events", queryset=Event.objects.filter(started_at__gte=datetime.now(pytz.utc))))
            .prefetch_related(
                Prefetch("lessons", queryset=Lesson.objects.filter(start_date__lte=datetime.now(pytz.utc)))
            )
        )
