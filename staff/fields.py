from rest_framework import serializers


class CategoryChoiceField(serializers.ChoiceField):
    def to_representation(self, obj):
        return self._choices[obj].label

    def to_internal_value(self, data):
        for key in self._choices:
            if key.label == data:
                return key

        self.fail('invalid_choice', input=data)
