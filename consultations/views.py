from datetime import datetime

import pytz
from django.db.models import Prefetch
from rest_framework import viewsets
from rest_framework.generics import ListAPIView

from consultations.models import Consultation
from consultations.serializers import ConsultationSerializer, SpecialistsAvailableTimeSerializer
from kindergarten.models import Lesson
from management.models import Holiday
from staff.models import Specialist, Event


class BaseAppointmentViewSet(viewsets.ModelViewSet):
    serializer_class = ConsultationSerializer
    http_method_names = ["get", "post", "put"]

    def get_queryset(self):
        return Consultation.objects.all()


class ConsultationViewSet(BaseAppointmentViewSet):
    pass


class PrimaryDiagnosticViewSet(BaseAppointmentViewSet):
    pass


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
