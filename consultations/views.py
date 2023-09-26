from rest_framework import viewsets

from consultations.models import Consultation
from consultations.serializers import ConsultationSerializer


class ConsultationViewSet(viewsets.ModelViewSet):
    serializer_class = ConsultationSerializer
    http_method_names = ["post"]

    def get_queryset(self):
        return Consultation.objects.all()
