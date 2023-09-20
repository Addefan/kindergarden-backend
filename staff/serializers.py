from django.db.models import Count
from rest_framework import serializers

from children.serializers import NotNestedChildSerializer
from staff.choices import CategoryChoices
from staff.models import Specialist, GovernmentAchievements, Results, Feedback, PedagogicalCertification, Event
from users.serializers import UserSerializer, NotNestedUserSerializer


class GovernmentAchievementsSerializer(serializers.ModelSerializer):
    specialist = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = GovernmentAchievements
        fields = '__all__'

    def validate(self, attrs):
        data = super(GovernmentAchievementsSerializer, self).validate(attrs)
        if self.context.get('specialist'):
            data['specialist'] = self.context.get('specialist')
        return data


class ResultsSerializer(serializers.ModelSerializer):
    specialist = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Results
        fields = '__all__'

    def validate(self, attrs):
        data = super(ResultsSerializer, self).validate(attrs)
        if self.context.get('specialist'):
            data['specialist'] = self.context.get('specialist')
        return data


class PedagogicalCertificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = PedagogicalCertification
        exclude = []


class PedagogicalCertificationStatsSerializer(serializers.Serializer):
    category = serializers.ChoiceField(choices=CategoryChoices.choices, read_only=True)
    quantity = serializers.IntegerField(read_only=True)


class SpecialistSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    governmentachievements_set = GovernmentAchievementsSerializer(many=True)
    results_set = ResultsSerializer(many=True)
    pedagogical_certifications = PedagogicalCertificationSerializer(many=True, read_only=True)

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        if not Specialist.objects.filter(user=validated_data['user']).count() == 0:
            raise serializers.ValidationError("Пользователь уже имеет информацию о специалисте")
        governmentachievements_set = validated_data.pop('governmentachievements_set')
        results_set = validated_data.pop('results_set')

        instance = super(SpecialistSerializer, self).create(validated_data)

        ga_serializer = GovernmentAchievementsSerializer(data=governmentachievements_set, many=True,
                                                         context={'specialist': instance})
        results_serializer = ResultsSerializer(data=results_set, many=True, context={'specialist': instance})

        ga_serializer.is_valid(raise_exception=True)
        results_serializer.is_valid(raise_exception=True)

        ga_serializer.save()
        results_serializer.save()

        instance.refresh_from_db()

        return instance

    class Meta:
        model = Specialist
        fields = '__all__'


class SpecialistBaseInfoSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)
    working_groups = serializers.SerializerMethodField("get_groups", read_only=True)

    def get_groups(self, obj):
        return obj.group_set.values("name")

    class Meta:
        model = Specialist
        fields = ["id", "first_name", "last_name", "university_degree", "overall_exp_years_count", "working_groups"]


class NotNestedSpecialistSerializer(serializers.ModelSerializer):
    user = NotNestedUserSerializer()

    class Meta:
        model = Specialist
        fields = '__all__'


class NotNestedSpecialistSmallSerializer(serializers.ModelSerializer):
    user = NotNestedUserSerializer()

    class Meta:
        model = Specialist
        fields = ('id', 'user', 'position')


class NotNestedSpecialistShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Specialist
        fields = "__all__"


class FeedbackCreateSerializer(serializers.ModelSerializer):

    def create(self, validated_data):
        validated_data['author'] = self.context['request'].user.specialist
        return super(FeedbackCreateSerializer, self).create(validated_data)

    class Meta:
        model = Feedback
        exclude = ('author',)


class FeedbackViewSerializer(serializers.ModelSerializer):
    author = NotNestedSpecialistSmallSerializer(read_only=True)
    child = NotNestedChildSerializer(read_only=True)

    class Meta:
        model = Feedback
        fields = '__all__'


class EventSerializer(serializers.ModelSerializer):
    specialist = serializers.SlugRelatedField(read_only=True, slug_field='user_id')

    class Meta:
        model = Event
        fields = "__all__"
