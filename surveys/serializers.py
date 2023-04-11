from rest_framework import serializers

from surveys.models import Survey, SurveyResult, UserAnswer


class UserAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserAnswer
        fields = '__all__'


class FilteredListSurveyResultSerializer(serializers.ListSerializer):
    user_answers = UserAnswerSerializer(many=True)

    def to_representation(self, data):
        if self.context.get('child_id'):
            data = data.filter(child=self.context['child_id'])
        return super(FilteredListSurveyResultSerializer, self).to_representation(data)

    class Meta:
        model = SurveyResult
        fields = '__all__'


class SurveyResultSerializer(serializers.ModelSerializer):
    user_answers = UserAnswerSerializer(many=True)

    class Meta:
        model = SurveyResult
        fields = '__all__'


class FilteredSurveyResultSerializer(serializers.ModelSerializer):
    user_answers = UserAnswerSerializer(many=True)

    class Meta:
        model = SurveyResult
        list_serializer_class = FilteredListSurveyResultSerializer
        fields = '__all__'


class SurveySerializer(serializers.ModelSerializer):
    survey_results = SurveyResultSerializer(many=True)

    class Meta:
        model = Survey
        fields = '__all__'


class FilteredSurveySerializer(serializers.ModelSerializer):
    survey_results = FilteredSurveyResultSerializer(many=True)


    def get_survey_results_serializer(self, obj):
        serializer_context = {'child_id': self.context.get('child_id') }
        survey_results = SurveyResult.objects.filter(survey=obj).all()
        serializer = FilteredSurveyResultSerializer(survey_results, many=True, context=serializer_context)
        return serializer.data

    class Meta:
        model = Survey
        fields = '__all__'


class SurveySpecialSerializer(serializers.ModelSerializer):
    survey_results = serializers.SerializerMethodField()

    def __init__(self, *args, results=None, **kwargs):
        self.results = results
        self.survey_results = serializers.SerializerMethodField()
        super(SurveySpecialSerializer, self).__init__(*args, **kwargs)

    def get_survey_results(self, instance):
        return SurveyResultSerializer(self.results, many=True).data


    class Meta:
        model = Survey
        fields = '__all__'


class SurveyResultExcelSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserAnswer
        fields = ['question', 'user_answer', 'point_value']


class OneSurveyResultSerializer(serializers.ModelSerializer):
    survey = SurveySerializer()
    class Meta:
        model = SurveyResult
        fields = ['interpretation_results', 'interpretation_percent', 'interpretation_level', 'created_at', 'survey']