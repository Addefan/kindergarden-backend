from datetime import datetime

import pytz
from django.db.models import Prefetch
from rest_framework import viewsets
from rest_framework.generics import ListAPIView

from consultations.enums import AppointmentType
from consultations.models import Consultation
from consultations.serializers import ConsultationSerializer, SpecialistsAvailableTimeSerializer, \
    PrimaryDiagnosticSerializer
from kindergarten.models import Lesson
from management.models import Holiday
from staff.models import Specialist, Event


class BaseAppointmentViewSet(viewsets.ModelViewSet):
    http_method_names = ["get", "post", "put"]


class ConsultationViewSet(BaseAppointmentViewSet):
    serializer_class = ConsultationSerializer

    def get_queryset(self):
        return Consultation.objects.filter(type=AppointmentType.consultation).all()


class PrimaryDiagnosticViewSet(BaseAppointmentViewSet):
    serializer_class = PrimaryDiagnosticSerializer

    def get_queryset(self):
        return Consultation.objects.filter(type=AppointmentType.diagnostic).all()


class SpecialistsAvailableTimeView(ListAPIView):
    serializer_class = SpecialistsAvailableTimeSerializer

    def get_serializer_context(self):
        holidays = Holiday.objects.filter(date__gte=datetime.now(pytz.utc)).all()
        return super().get_serializer_context() | {"holidays": holidays}

    def get_queryset(self):
        queryset = Specialist.objects.filter(is_in_fam_sup_center=True).select_related("user").prefetch_related(
            Prefetch("consultations", queryset=Consultation.objects.filter(start_time__gte=datetime.now(pytz.utc)))
        ).prefetch_related(
            Prefetch("events", queryset=Event.objects.filter(started_at__gte=datetime.now(pytz.utc)).all())
        ).prefetch_related(
            Prefetch("lessons", queryset=Lesson.objects.filter(start_date__lte=datetime.now(pytz.utc)).all())
        ).all()

        return queryset
