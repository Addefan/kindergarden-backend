from collections import OrderedDict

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

            if (title not in representation) or \
                    (title in representation and test_result["date"] > representation[title]["date"]):
                representation[test_result.pop("title")] = test_result

        return representation
