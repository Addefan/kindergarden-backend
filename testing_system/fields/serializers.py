from collections import OrderedDict

from drf_yasg import openapi
from rest_framework import serializers


class SessionListField(serializers.JSONField):
    """
    Example:
        List [{'title': 'a', 'score': 1, 'result': 'c'},
         {'title': 'b', 'score': 2, 'result': 'd'}]
        is serialized into {'a': {'score': 1, 'result': 'c'},
         'b': {'score': 2, 'result': 'd'}}
    """

    def to_representation(self, value):
        representation: OrderedDict = OrderedDict()
        for test_result in value:
            title = test_result.get("title")
            if title is None:
                continue

            representation[test_result.pop("title")] = test_result
            representation[title]["level"] = 1

            for interpretation_level in self.context["interpretation_levels"]:
                if (
                    title == interpretation_level["test__name"]
                    and interpretation_level["score_from"]
                    <= representation[title]["score"]
                    <= interpretation_level["score_to"]
                ):
                    representation[title]["level"] = interpretation_level["level"]
                    break

        return representation

    class Meta:
        swagger_schema_fields = {
            "type": openapi.TYPE_OBJECT,
            "title": "Diagnostics detail",
            "properties": {
                "<diagnostics title>": openapi.Schema(
                    title="Diagnostics title. It's dynamic field",
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "score": openapi.Schema(
                            title="Total score count",
                            type=openapi.TYPE_INTEGER,
                        ),
                        "result": openapi.Schema(
                            title="Session result interpretation text",
                            type=openapi.TYPE_STRING,
                        ),
                        "date": openapi.Schema(
                            title="Diagnostics passing date in ISO format", type=openapi.TYPE_STRING
                        ),
                    },
                    required=["score", "result", "date"],
                )
            },
            "required": ["<diagnostics title>"],
        }


class ChildVariantListField(serializers.ListField):
    def to_representation(self, value):
        raw_dataset: dict[str, int] = {}
        dataset: list[dict[str, int]] = []

        for item in value:
            raw_dataset[item.get("child")] = raw_dataset.get(item["child"], 0) + item["score"]

        for child, score in raw_dataset.items():
            dataset.append({"child": child, "score": score})

        return dataset

    class Meta:
        swagger_schema_fields = {
            "title": "Child's chosen variant detail nested serializers list",
            "type": openapi.TYPE_ARRAY,
            "items": openapi.Items(
                type=openapi.TYPE_OBJECT,
                properties={
                    "child": openapi.Schema(type=openapi.TYPE_STRING),
                    "score": openapi.Schema(type=openapi.TYPE_NUMBER),
                },
            ),
            "required": ["child", "score"],
        }
