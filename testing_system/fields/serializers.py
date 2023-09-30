from collections import OrderedDict, Counter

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


class SessionDetailsField(serializers.JSONField):
    def to_representation(self, value):
        representation: OrderedDict = OrderedDict()

        for test_result in value:
            title = test_result.get("title")
            if title is None:
                continue

            title = test_result.pop("title")
            representation[title] = representation.get(title, 0) + test_result.get("score")

        return representation
