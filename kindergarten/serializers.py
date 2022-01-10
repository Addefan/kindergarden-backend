from rest_framework import serializers

from children.serializers import ChildSerializer
from kindergarten.models import VBMAPP, VbmappFirstLevel, VbmappSecondLevel, VbmappThirdLevel, Group, Course, \
    IndividualVisit, GroupVisit
from staff.serializers import SpecialistSerializer


class VBMAPPSerializer(serializers.ModelSerializer):
    tester = SpecialistSerializer(read_only=True)

    class Meta:
        model = VBMAPP
        fields = '__all__'

    def create(self, validated_data):
        validated_data['tester'] = self.context['request'].user.specialist
        return super(VBMAPPSerializer, self).create(validated_data)


class VBMAPPFirstLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = VbmappFirstLevel
        fields = '__all__'


class VBMAPPSecondLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = VbmappSecondLevel
        fields = '__all__'


class VBMAPPThirdLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = VbmappThirdLevel
        fields = '__all__'


class GroupSerializer(serializers.ModelSerializer):
    child_set = ChildSerializer(many=True, read_only=True)

    class Meta:
        model = Group
        fields = '__all__'


class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = '__all__'


class IndividualVisitSerializer(serializers.ModelSerializer):
    class Meta:
        model = IndividualVisit
        fields = '__all__'

    def validate(self, data):
        course: Course = data['course']
        child = data['child']
        if child not in course.attenders.all():
            raise serializers.ValidationError({'child': 'Child is not stated as attender of the given course'})
        return data

    def create(self, validated_data):
        IndividualVisit.objects.filter(child=validated_data['child'], course=validated_data['course'],
                                       date=validated_data['date']).delete()
        return super(IndividualVisitSerializer, self).create(validated_data)


class GroupVisitSerializer(serializers.ModelSerializer):
    class Meta:
        model = GroupVisit
        fields = '__all__'

    def create(self, validated_data):
        GroupVisit.objects.filter(child=validated_data['child'], date=validated_data['date']).delete()
        return super(GroupVisitSerializer, self).create(validated_data)

class CountSerializer(serializers.Serializer):
    total = serializers.IntegerField()
