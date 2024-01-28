from rest_framework import serializers


class PercentField(serializers.FloatField):
    def to_representation(self, value):
        return f"{value * 100:.2f}%"
