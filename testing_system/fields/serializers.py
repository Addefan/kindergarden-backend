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
                            title="Diagnostics passing date in ISO format",
                            type=openapi.TYPE_STRING
                        )
                    },
                    required=["score", "result", "date"]
                )
            },
            "required": ["<diagnostics title>"],
        }


class SessionDetailsField(serializers.JSONField):
    """
    Example:
        {'title': 'a', 'score': 1},
        {'title': 'b', 'score': 2}]
        is serialized into {'a': 1, 'b': 2}
    """

    def to_representation(self, value):
        representation: OrderedDict = OrderedDict()

        for test_result in value:
            title = test_result.get("title")
            if title is None:
                continue

            title = test_result.pop("title")
            representation[title] = representation.get(title, 0) + test_result.get("score")

        return representation

    class Meta:
        swagger_schema_fields = {
            "type": openapi.TYPE_OBJECT,
            "title": "Diagnostics questions detail",
            "properties": {
                "<question_title>": openapi.Schema(
                    title="Score count based on question answers. It's dynamic field",
                    type=openapi.TYPE_NUMBER,
                ),
            },
            "required": ["<question_title>"],
        }
