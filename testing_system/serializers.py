from drf_yasg import openapi
from rest_framework import serializers

from testing_system.fields import SessionListField
from testing_system.models import Test, InterpretationRanges, Question, Variant, Session


class VariantSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)

    class Meta:
        model = Variant
        exclude = ['question']


class TestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Test
        fields = ["id", "name", "hash"]


class QuestionSerializer(serializers.ModelSerializer):
    variants = VariantSerializer(many=True)

    class Meta:
        model = Question
        fields = ["name", "order", "type", "variants", "is_required", "test", "id"]

    def create(self, validated_data):
        variants_data = validated_data.pop('variants', [])
        question = Question.objects.create(**validated_data)

        for variant_data in variants_data:
            Variant.objects.create(question=question, **variant_data)

        return question

    def update(self, instance, validated_data):
        variants_data = validated_data.pop('variants', [])
        variants_data_dict = dict((v.id, v) for v in instance.variants.all())
        instance = super().update(instance, validated_data)

        for variant_data in variants_data:
            if 'id' in variant_data:
                variant = variants_data_dict.pop(variant_data['id'])
                variant_data.pop('id')
                for key in variant_data.keys():
                    setattr(variant, key, variant_data[key])

                variant.save()
            else:
                Variant.objects.create(question=instance, **variant_data)

        if len(variants_data_dict) > 0:
            for item in variants_data_dict.values():
                item.delete()

        return instance


class InterpretationRangesSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterpretationRanges
        fields = ["interpretation_text", "score_from", "score_to", 'test', 'id']


class TestExportImportSerializer(serializers.ModelSerializer):
    interpretation_ranges = InterpretationRangesSerializer(many=True)
    questions = QuestionSerializer(many=True)

    class Meta:
        model = Test
        fields = ["name", "description", "interpretation_ranges", "questions"]


class TestListSerializer(TestSerializer):
    is_passed = serializers.BooleanField(read_only=True)

    class Meta(TestSerializer.Meta):
        fields = ["name", "hash", "description", "is_passed", "is_main"]


class SessionListAggregatedByChildSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    full_name = serializers.CharField()
    results = SessionListField()


class ChildVariantSerializer(serializers.ListSerializer):
    child = serializers.CharField()
    score = serializers.FloatField()
    
    def to_representation(self, data):
        raw_dataset: dict[str, int] = {}
        dataset: list[dict[str, int]] = []

        for item in data:
            raw_dataset[item.get("child")] = raw_dataset.get(item["child"], 0) + item["score"]

        for question, score in raw_dataset.items():
            dataset.append({"child": question, "score": score})

        return dataset

    class Meta:
        swagger_schema_fields = {
            'title': 'Child\'s chosen variant detail nested serializer',
            'type': openapi.TYPE_ARRAY,
            'items': openapi.Items(type=openapi.TYPE_OBJECT, properties={
                'child': openapi.Schema(type=openapi.TYPE_STRING),
                'score': openapi.Schema(type=openapi.TYPE_NUMBER),
            }),
            'required': ['child', 'score']
        }


class SessionDetailAggregatedByChildSerializer(serializers.Serializer):
    results = ChildVariantSerializer()
    question = serializers.CharField(source="session__answer__answervariant__variant__question__name")


class RadarChartSessionSerializer(serializers.ModelSerializer):
    test_id = serializers.IntegerField(source="test.id")
    test_name = serializers.CharField(source="test.name")
    level = serializers.IntegerField(default=1)

    class Meta:
        model = Session
        fields = ["id", "test_id", "test_name", "started_at", "score_count", "level",]


class GroupedByMonthRadarChartSessionSerializer(serializers.Serializer):
    month = serializers.IntegerField(max_value=12, min_value=1)
    sessions = RadarChartSessionSerializer(many=True, read_only=True)


class GroupedByTestRadarChartSessionSerializer(serializers.Serializer):
    test_name = serializers.CharField(max_length=500)
    sessions_grouped_by_month = GroupedByMonthRadarChartSessionSerializer(many=True, read_only=True)
