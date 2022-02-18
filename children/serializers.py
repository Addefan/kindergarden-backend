from rest_framework import serializers

from children.models import Child, Anamnesis, BirthCertificate, MedicalData, Application
from kindergarten.serializers import GroupVisitSerializer, IndividualVisitSerializer
from users.serializers import UserSerializer


class ChildSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    group = serializers.PrimaryKeyRelatedField(read_only=True)
    group_visits = GroupVisitSerializer(read_only=True, many=True, source="groupvisit_set")
    individual_visits = IndividualVisitSerializer(read_only=True, many=True, source="individualvisit_set")

    class Meta:
        model = Child

        fields = '__all__'

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super(ChildSerializer, self).create(validated_data)


class AnamnesisSerializer(serializers.ModelSerializer):
    class Meta:
        model = Anamnesis
        fields = '__all__'

    def validate(self, data):
        user = self.context['request'].user
        if data['child'].user != user:
            raise serializers.ValidationError({'child': "Not your child"})
        return data


class BirthCertificateSerializer(serializers.ModelSerializer):
    class Meta:
        model = BirthCertificate
        fields = '__all__'

    def validate(self, data):
        user = self.context['request'].user
        if data['child'].user != user:
            raise serializers.ValidationError({'child': "Not your child"})
        return data


class MedicalDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = MedicalData
        fields = '__all__'

    def validate(self, data):
        user = self.context['request'].user
        if data['child'].user != user:
            raise serializers.ValidationError({'child': "Not your child"})
        return data


class ApplicationSerializer(serializers.ModelSerializer):
    status = serializers.CharField(read_only=True)

    class Meta:
        model = Application
        fields = '__all__'

    def validate(self, data):
        user = self.context['request'].user
        if data['child'].user != user:
            raise serializers.ValidationError({'child': "Not your child"})
        if Application.objects.filter(child=data['child'], status=Application.Statuses.ON_APPROVAL).count() > 0:
            raise serializers.ValidationError({'child': 'Child already has an application assigned for approvement'})
        return data
