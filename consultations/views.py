from datetime import datetime

import pytz
from django.db.models import Prefetch
from rest_framework import viewsets
from rest_framework.generics import ListAPIView

from consultations.models import Consultation
from consultations.serializers import ConsultationSerializer, SpecialistsAvailableTimeSerializer
from staff.models import Specialist, Event


class ConsultationViewSet(viewsets.ModelViewSet):
    serializer_class = ConsultationSerializer
    http_method_names = ["get", "post", "put"]

    def get_queryset(self):
        return Consultation.objects.all()


class SpecialistsAvailableTimeView(ListAPIView):
    serializer_class = SpecialistsAvailableTimeSerializer

    def get_queryset(self):
        queryset = Specialist.objects.prefetch_related(
            Prefetch("consultations", queryset=Consultation.objects.filter(start_time__gt=datetime.now(pytz.utc)))
        ).select_related("user").prefetch_related(Prefetch("events", queryset=Event.objects.only("started_at", "ended_at"))).all()

        return queryset
