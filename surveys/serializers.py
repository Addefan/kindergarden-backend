from rest_framework import serializers

from surveys.models import Survey, SurveyResult, UserAnswer


class UserAnswerSerializer(serializers.ModelSerializer):
    info = serializers.DictField(read_only=True, required=False)

    class Meta:
        model = UserAnswer
        fields = '__all__'


class SurveyResultSerializer(serializers.ModelSerializer):
    user_answers = UserAnswerSerializer(many=True)

    class Meta:
        model = SurveyResult
        fields = '__all__'


class SurveySerializer(serializers.ModelSerializer):
    survey_results = SurveyResultSerializer(many=True)

    class Meta:
        model = Survey
        fields = '__all__'
