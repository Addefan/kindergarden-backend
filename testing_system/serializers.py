from drf_yasg.utils import swagger_serializer_method
from rest_framework import serializers

from testing_system.fields import SessionListField
from testing_system.fields.serializers import ChildVariantListField
from testing_system.models import Test, InterpretationRanges, Question, Variant, Session, YandexFormResult
from testing_system.services import set_interpretation_range_level


class VariantSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)

    class Meta:
        model = Variant
        exclude = ["question"]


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
        variants_data = validated_data.pop("variants", [])
        question = Question.objects.create(**validated_data)
        variants = []

        for variant_data in variants_data:
            variants.append(Variant(question=question, **variant_data))
        Variant.objects.bulk_create(variants)

        return question

    def update(self, instance, validated_data):
        updated_variants = []
        created_variants = []
        fields = [field.name for field in Variant._meta.fields if field.name != "id"]

        variants_data = validated_data.pop("variants", [])
        variants_data_dict = dict((v.id, v) for v in instance.variants.all())
        instance = super().update(instance, validated_data)

        for variant_data in variants_data:
            variant_id = variant_data.pop("id", None)

            if variants_data_dict.get(variant_id) is not None:
                variant = variants_data_dict.pop(variant_id)
                for key in variant_data.keys():
                    setattr(variant, key, variant_data[key])

                updated_variants.append(variant)
            else:
                created_variants.append(Variant(question=instance, **variant_data))

        if created_variants:
            Variant.objects.bulk_create(created_variants)
        if updated_variants:
            Variant.objects.bulk_update(updated_variants, fields=fields)

        if len(variants_data_dict) > 0:
            for item in variants_data_dict.values():
                item.delete()

        return instance


class InterpretationRangesSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterpretationRanges
        fields = ["interpretation_text", "score_from", "score_to", "test", "id"]


class TestExportImportSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True)

    class Meta:
        model = Test
        fields = ["name", "description", "questions"]


class TestListSerializer(TestSerializer):
    is_passed = serializers.BooleanField(read_only=True)

    class Meta(TestSerializer.Meta):
        fields = ["name", "hash", "description", "is_passed", "is_main"]


class SessionListAggregatedByChildSerializer(serializers.Serializer):
    id = serializers.IntegerField(source="child_id")
    full_name = serializers.CharField()
    results = SessionListField()


class ChildVariantSerializer(serializers.Serializer):
    child = serializers.CharField()
    score = serializers.FloatField(source="score_count")


class SessionConclusionSerializer(ChildVariantSerializer):
    child = serializers.CharField(source="full_name")
    level = serializers.SerializerMethodField(method_name="get_level")

    @swagger_serializer_method(serializer_or_field=serializers.IntegerField)
    def get_level(self, obj):
        return set_interpretation_range_level(
            obj["score_count"], self.context["interpretation_levels"], self.context.get("title")
        )


class SessionListConclusionSerializer(serializers.Serializer):
    id = serializers.IntegerField(source="test_id")
    name = serializers.CharField(source="test__name")
    results = serializers.SerializerMethodField(method_name="get_results")

    @swagger_serializer_method(serializer_or_field=SessionConclusionSerializer(many=True))
    def get_results(self, obj):
        context = self.context | {"title": obj["test__name"]}
        serializer = SessionConclusionSerializer(obj["results"], many=True, context=context)
        return serializer.data


class SessionDetailAggregatedByChildSerializer(serializers.Serializer):
    results = ChildVariantListField(child=ChildVariantSerializer(many=True))
    question = serializers.CharField(source="answer__answervariant__variant__question__name")


class RadarChartSessionSerializer(serializers.ModelSerializer):
    test_id = serializers.IntegerField(source="test.id")
    test_name = serializers.CharField(source="test.name")
    level = serializers.IntegerField(default=1)

    class Meta:
        model = Session
        fields = [
            "id",
            "test_id",
            "test_name",
            "started_at",
            "score_count",
            "level",
        ]


class GroupedByMonthRadarChartSessionSerializer(serializers.Serializer):
    month = serializers.IntegerField(max_value=12, min_value=1)
    sessions = RadarChartSessionSerializer(many=True, read_only=True)


class GroupedByTestRadarChartSessionSerializer(serializers.Serializer):
    test_name = serializers.CharField(max_length=500)
    sessions_grouped_by_month = GroupedByMonthRadarChartSessionSerializer(many=True, read_only=True)


class YandexFormResultCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = YandexFormResult
        fields = (
            "id",
            "author",
            "answers",
        )
