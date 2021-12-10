from rest_framework import serializers

from parents.models import Passport, Parent


class PassportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Passport
        fields = "__all__"

    def validate(self, data):
        parent_id = data['parent']
        parent = Parent.objects.get(id=parent_id)
        if parent.user != self.context['request'].user:
            raise serializers.ValidationError({"parent": "Invalid parent id"})
        return data


class ParentSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Parent
        exclude = ('created_at', 'updated_at')

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super(ParentSerializer, self).create(validated_data)