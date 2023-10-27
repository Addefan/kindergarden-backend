from datetime import datetime
from django.shortcuts import render

import pytz
from django.db.models import Prefetch
from rest_framework import viewsets
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny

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


class BaseAppointmentViewSet(viewsets.ModelViewSet):
    http_method_names = ["get", "post"]
    permission_classes = [AllowAny]


class ConsultationViewSet(BaseAppointmentViewSet):
    serializer_class = ConsultationSerializer

    def get_queryset(self):
        return Appointment.objects.filter(type=AppointmentType.consultation).all()

    def create(self, request, *args, **kwargs):
        response = super(ConsultationViewSet, self).create(request, *args, **kwargs)
        send_successful_consultation_creation_mail.delay(response.data.get("id"))
        return response


class PrimaryDiagnosticViewSet(BaseAppointmentViewSet):
    serializer_class = PrimaryDiagnosticSerializer

    def get_queryset(self):
        return Appointment.objects.filter(type=AppointmentType.diagnostic)


class SpecialistsAvailableTimeView(ListAPIView):
    serializer_class = SpecialistsAvailableTimeSerializer
    permission_classes = [AllowAny]

    def get_serializer_context(self):
        holidays = Holiday.objects.filter(date__gte=datetime.now(pytz.utc)).all()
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

def index_view(request):
    if request.method == "GET":
        return render(request, "consultations/test.html")
