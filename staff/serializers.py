from django.db.models import Count
from django.forms import model_to_dict
from rest_framework import serializers

from children.serializers import NotNestedChildSerializer
from staff.choices import CategoryChoices
from staff.fields import CategoryChoiceField
from staff.models import Specialist, GovernmentAchievements, Results, Feedback, PedagogicalCertification, Event
from users.serializers import UserSerializer, NotNestedUserSerializer


class GovernmentAchievementsSerializer(serializers.ModelSerializer):
    specialist = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = GovernmentAchievements
        fields = "__all__"

    def validate(self, attrs):
        data = super(GovernmentAchievementsSerializer, self).validate(attrs)
        if self.context.get("specialist"):
            data["specialist"] = self.context.get("specialist")
        return data


class ResultsSerializer(serializers.ModelSerializer):
    specialist = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Results
        fields = "__all__"

    def validate(self, attrs):
        data = super(ResultsSerializer, self).validate(attrs)
        if self.context.get("specialist"):
            data["specialist"] = self.context.get("specialist")
        return data


class PedagogicalCertificationSerializer(serializers.ModelSerializer):
    category = CategoryChoiceField(choices=CategoryChoices)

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
        validated_data["user"] = self.context["request"].user
        if not Specialist.objects.filter(user=validated_data["user"]).count() == 0:
            raise serializers.ValidationError("Пользователь уже имеет информацию о специалисте")
        governmentachievements_set = validated_data.pop("governmentachievements_set")
        results_set = validated_data.pop("results_set")

        instance = super(SpecialistSerializer, self).create(validated_data)

        ga_serializer = GovernmentAchievementsSerializer(
            data=governmentachievements_set, many=True, context={"specialist": instance}
        )
        results_serializer = ResultsSerializer(data=results_set, many=True, context={"specialist": instance})

        ga_serializer.is_valid(raise_exception=True)
        results_serializer.is_valid(raise_exception=True)

        ga_serializer.save()
        results_serializer.save()

        instance.refresh_from_db()

        return instance

    class Meta:
        model = Specialist
        fields = "__all__"


class SpecialistBaseInfoSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)
    working_groups = serializers.SerializerMethodField("get_groups", read_only=True)
    pedagogical_certifications = serializers.SerializerMethodField("get_pedagogical_certifications", read_only=True)
    profile_completeness = serializers.SerializerMethodField("get_profile_completeness", read_only=True)

    def get_groups(self, obj):
        return [group.name for group in obj.group_set.all()]

    def get_pedagogical_certifications(self, obj):
        return [pc.year for pc in obj.pedagogical_certifications.all()]

    def get_profile_completeness(self, obj):
        not_null_fields = len(list(filter(lambda x: bool(x) or isinstance(x, int), model_to_dict(obj).values())))
        fields = len(obj._meta.fields)
        return round(not_null_fields / fields * 100, 2)

    class Meta:
        model = Specialist
        fields = [
            "id",
            "first_name",
            "last_name",
            "is_in_fam_sup_center",
            "working_groups",
            "university_degree",
            "overall_exp_years_count",
            "kpfu_employee_page_url",
            "pedagogical_certifications",
            "profile_completeness",
        ]


class NotNestedSpecialistSerializer(serializers.ModelSerializer):
    user = NotNestedUserSerializer()

    class Meta:
        model = Specialist
        fields = "__all__"


class NotNestedSpecialistSmallSerializer(serializers.ModelSerializer):
    user = NotNestedUserSerializer()

    class Meta:
        model = Specialist
        fields = ("id", "user", "position")


class NotNestedSpecialistShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Specialist
        fields = "__all__"


class FeedbackCreateSerializer(serializers.ModelSerializer):
    def create(self, validated_data):
        validated_data["author"] = self.context["request"].user.specialist
        return super(FeedbackCreateSerializer, self).create(validated_data)

    class Meta:
        model = Feedback
        exclude = ("author",)


class FeedbackViewSerializer(serializers.ModelSerializer):
    author = NotNestedSpecialistSmallSerializer(read_only=True)
    child = NotNestedChildSerializer(read_only=True)

    class Meta:
        model = Feedback
        fields = "__all__"


class EventSerializer(serializers.ModelSerializer):
    specialist = serializers.SlugRelatedField(read_only=True, slug_field="user_id")

    class Meta:
        model = Event
        fields = "__all__"

    def create(self, validated_data):
        validated_data["specialist"] = Specialist.objects.get(user=self.context["request"].user)
        return Event.objects.create(**validated_data)


class EventWithoutUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        exclude = ["specialist"]
