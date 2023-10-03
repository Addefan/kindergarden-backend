from datetime import datetime, timedelta

import pytz
from datetimerange import DateTimeRange
from django.db.models import Prefetch
from rest_framework import viewsets
from rest_framework.generics import ListAPIView

from consultations.models import Consultation
from consultations.serializers import ConsultationSerializer, SpecialistsAvailableTimeSerializer
from consultations.services import get_specialists_available_times
from staff.models import Specialist


class ConsultationViewSet(viewsets.ModelViewSet):
    serializer_class = ConsultationSerializer
    http_method_names = ["post", "get"]

    def get_queryset(self):
        return Consultation.objects.all()


class SpecialistsAvailableTimeView(ListAPIView):
    serializer_class = SpecialistsAvailableTimeSerializer

    def get_queryset(self):
        queryset = Specialist.objects.prefetch_related(
            Prefetch("consultations", queryset=Consultation.objects.filter(start_time__gt=datetime.now(pytz.utc)))
        ).select_related("user").all()

        available_times = get_specialists_available_times(queryset=queryset)

        return queryset
