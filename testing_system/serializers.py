from rest_framework import serializers

from testing_system.models import Test, InterpretationRanges, Question, Variant


class VariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Variant
        fields = ["text", "score", "ind_edu_program_text"]


class QuestionSerializer(serializers.ModelSerializer):
    variants = VariantSerializer(many=True)

    class Meta:
        model = Question
        fields = ["name", "order", "type", "variants"]


class InterpretationRangesSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterpretationRanges
        fields = ["interpretation_text", "score_from", "score_to"]


class TestExportImportSerializer(serializers.ModelSerializer):
    interpretation_ranges = InterpretationRangesSerializer(many=True)
    questions = QuestionSerializer(many=True)

    class Meta:
        model = Test
        fields = ['name', 'description', 'interpretation_ranges', 'questions']
