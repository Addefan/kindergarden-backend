from rest_framework import serializers

from surveys.models import Survey


class SurveySerializer(serializers.ModelSerializer):
    info = serializers.DictField(read_only=True, required=False)

    class Meta:
        model = Survey
        fields = '__all__'
