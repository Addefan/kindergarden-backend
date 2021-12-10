from rest_framework import serializers

from children.models import Child
from parents.models import Parent


class ChildSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True, many=True)
    group = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Child
        fields = "__all__"

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super(ChildSerializer, self).create(validated_data)
