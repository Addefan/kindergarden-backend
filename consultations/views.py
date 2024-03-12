from datetime import datetime
from django.shortcuts import render

import pytz
from django.db.models import Prefetch, Q, Count
from rest_framework import viewsets, mixins
from rest_framework.generics import ListAPIView, GenericAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from consultations.enums import AppointmentType
from consultations.filters import AppointmentsSpecialistFilterSet, AppointmentsSpecialistFilterBackend
from consultations.models import Appointment
from consultations.serializers import (
    SpecialistsConsultationAvailableTimesSerializer,
    PrimaryDiagnosticCreatingSerializer,
    SpecialistPrimaryDiagnosticAvailableTimesSerializer,
    PrimaryDiagnosticUpdatingSerializer,
    ConsultationUpdatingSerializer,
    ConsultationCreatingSerializer,
    AppointmentSerializer,
    AppointmentBaseInfoSerializer,
    ConsultationsPrimaryDiagnosticsAnalyticsSerializer,
)
from consultations.tasks import send_successful_consultation_creation_mail
from core.defaults.permissions import IsSpecialist, IsSuperuser
from kindergarten.models import Lesson
from management.models import Holiday
from staff.models import Specialist, Event


class AppointmentsListView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = AppointmentBaseInfoSerializer
    filter_backends = (AppointmentsSpecialistFilterBackend,)
    filterset_class = AppointmentsSpecialistFilterSet

    def get_queryset(self):
        return Appointment.objects.filter(Q(start_time__isnull=False) & Q(end_time__isnull=False))


class ConsultationViewSet(viewsets.ModelViewSet):
    permission_classes = [AllowAny]
    serializer_class = AppointmentSerializer
    http_method_names = ["get", "post", "put"]

    def get_queryset(self):
        return Appointment.objects.filter(type=AppointmentType.consultation)

    def get_serializer_class(self):
        if self.action == "update":
            return ConsultationUpdatingSerializer
        elif self.action == "create":
            return ConsultationCreatingSerializer
        return AppointmentSerializer

    def create(self, request, *args, **kwargs):
        response = super(ConsultationViewSet, self).create(request, *args, **kwargs)
        send_successful_consultation_creation_mail.delay(response.data.get("id"))
        return response


class PrimaryDiagnosticViewSet(viewsets.ModelViewSet):
    permission_classes = [AllowAny]
    serializer_class = AppointmentSerializer
    http_method_names = ["get", "post", "put"]

    def get_queryset(self):
        filter_params = Q(type=AppointmentType.diagnostic)
        if self.action == "list":
            filter_params &= Q(start_time__isnull=True)
        return Appointment.objects.filter(filter_params)

    def get_serializer_class(self):
        if self.action == "update":
            return PrimaryDiagnosticUpdatingSerializer
        elif self.action == "create":
            return PrimaryDiagnosticCreatingSerializer
        return AppointmentSerializer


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
                Prefetch("consultations", queryset=Appointment.objects.filter(start_time__gte=datetime.now(pytz.utc))),
                Prefetch("events", queryset=Event.objects.filter(started_at__gte=datetime.now(pytz.utc))),
                Prefetch("lessons", queryset=Lesson.objects.filter(start_date__gte=datetime.now(pytz.utc))),
            )
        )


class SpecialistsPrimaryDiagnosticAvailableTimesView(
    AvailableTimesContextMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    serializer_class = SpecialistPrimaryDiagnosticAvailableTimesSerializer
    permission_classes = [IsSpecialist]

    def get_queryset(self):
        return (
            Specialist.objects.filter(Q(is_in_fam_sup_center=True) & Q(id=self.kwargs.get("pk")))
            .select_related("user")
            .prefetch_related(
                Prefetch("consultations", queryset=Appointment.objects.filter(start_time__gte=datetime.now(pytz.utc))),
                Prefetch("events", queryset=Event.objects.filter(started_at__gte=datetime.now(pytz.utc))),
                Prefetch("lessons", queryset=Lesson.objects.filter(start_date__lte=datetime.now(pytz.utc))),
            )
        )


def index_view(request):
    if request.method == "GET":
        return render(request, "consultations/test.html")


class ConsultationsPrimaryDiagnosticAnalyticsView(GenericAPIView):
    queryset = (
        Appointment.objects.filter(end_time__lt=datetime.now(pytz.utc))
        .values("type", "diagnosis", "child_age")
        .annotate(count=Count("id"))
        .order_by("child_age")
    )
    serializer_class = ConsultationsPrimaryDiagnosticsAnalyticsSerializer
    permission_classes = (IsSuperuser,)

    def get(self, request, *args, **kwargs):
        return Response(self.get_serializer(self.get_queryset()).data)
