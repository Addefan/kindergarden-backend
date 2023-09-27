from rest_framework import viewsets
from rest_framework.generics import ListAPIView

from consultations.models import Consultation
from consultations.serializers import ConsultationSerializer, SpecialistsAvailableTimeSerializer
from staff.models import Specialist


class ConsultationViewSet(viewsets.ModelViewSet):
    serializer_class = ConsultationSerializer
    http_method_names = ["post"]

    def get_queryset(self):
        return Consultation.objects.all()


class SpecialistsAvailableTimeView(ListAPIView):
    serializer_class = SpecialistsAvailableTimeSerializer

    def get_queryset(self):
        return Specialist.objects.prefetch_related("consultations").select_related("user").all()
