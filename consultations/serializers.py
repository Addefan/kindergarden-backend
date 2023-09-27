from rest_framework import serializers

from consultations.models import Consultation


class ConsultationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Consultation
        fields = ("id", "full_name", "phone_number", "email", "child_age", "reason", "specialist",
                  "start_time", "end_time",)
