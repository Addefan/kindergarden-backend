from collections import OrderedDict

from django.core.exceptions import ObjectDoesNotExist
from drf_yasg.utils import swagger_serializer_method
from rest_framework import serializers

from children.models import Child
from children.serializers import NotNestedChildSimpleSerializer
from kindergarten.fields import PercentField
from kindergarten.group_and_course_serializers import NotNestedCourseSerializer, GroupWithChildrenSerializer
from kindergarten.models import (
    VBMAPP,
    VbmappFirstLevel,
    VbmappSecondLevel,
    VbmappThirdLevel,
    Course,
    IndividualVisit,
    GroupVisit,
    GroupTask,
    GroupTaskMark,
    TaskFile,
    CourseEvent,
    CourseEventTask,
    CourseEventTaskMark,
    HomeWorkMark,
    Lesson,
    HomeWork,
    LessonComment,
    Menu,
    Dish,
    Group,
)
from kindergarten.services import (
    vbmapp_interpreter,
    vbmapp_interpretation_percent,
    check_is_lesson_not_in_working_time,
    check_is_lesson_intersecting_existing_lessons,
    VBMAPPService,
    get_compressed_image,
)
from management.serializers import HolidaySerializer
from staff.serializers import (
    NotNestedSpecialistSerializer,
    NotNestedSpecialistSmallSerializer,
    NotNestedSpecialistShortSerializer,
    EventWithoutUserSerializer,
)
from users.enums import BaseUserRole
from users.serializers import NotNestedUserSerializer, EducationalAreaSerializer


class InterpretationSerializer(serializers.Serializer):
    level_1 = serializers.CharField(allow_null=True)
    level_2 = serializers.CharField(allow_null=True)
    level_3 = serializers.CharField(allow_null=True)
    level_1_percent = serializers.FloatField(allow_null=True)
    level_2_percent = serializers.FloatField(allow_null=True)
    level_3_percent = serializers.FloatField(allow_null=True)


class VBMAPPSerializer(serializers.ModelSerializer):
    tester = NotNestedSpecialistSmallSerializer(read_only=True)
    points = serializers.FloatField(read_only=True)
    interpretations = serializers.SerializerMethodField("get_interpretations")

    def get_interpretations(self, obj):
        try:
            first_level_points = obj.vbmappfirstlevel.points
        except ObjectDoesNotExist:
            first_level_points = None

        try:
            second_level_points = obj.vbmappsecondlevel.points
        except ObjectDoesNotExist:
            second_level_points = None

        try:
            third_level_points = obj.vbmappthirdlevel.points
        except ObjectDoesNotExist:
            third_level_points = None

        serializer = InterpretationSerializer(
            data={
                "level_1": vbmapp_interpreter(first_level_points, 1),
                "level_2": vbmapp_interpreter(second_level_points, 2),
                "level_3": vbmapp_interpreter(third_level_points, 3),
                "level_1_percent": vbmapp_interpretation_percent(first_level_points, 1),
                "level_2_percent": vbmapp_interpretation_percent(second_level_points, 2),
                "level_3_percent": vbmapp_interpretation_percent(third_level_points, 3),
            }
        )
        serializer.is_valid()
        return serializer.validated_data

    class Meta:
        model = VBMAPP
        fields = "__all__"

    def create(self, validated_data):
        validated_data["tester"] = self.context["request"].user.specialist
        return super(VBMAPPSerializer, self).create(validated_data)


class VBMAPPFirstLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = VbmappFirstLevel
        fields = "__all__"


class VBMAPPSecondLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = VbmappSecondLevel
        fields = "__all__"


class VBMAPPThirdLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = VbmappThirdLevel
        fields = "__all__"


class AggregatedByChildVBMAPPResultBaseSerializer(serializers.Serializer):
    level = serializers.IntegerField()


class AggregatedByChildVBMAPPResultListSerializer(AggregatedByChildVBMAPPResultBaseSerializer):
    score = serializers.FloatField()


class AggregatedByChildVBMAPPResultDetailSerializer(AggregatedByChildVBMAPPResultBaseSerializer):
    first_level_points = serializers.FloatField()
    second_level_points = serializers.FloatField()
    third_level_points = serializers.FloatField()


class VBMAPPDetailSerializer(serializers.Serializer):
    mand = serializers.FloatField()
    visual_perception = serializers.FloatField()
    imitation = serializers.FloatField()
    spontaneous_vocal_behavior = serializers.FloatField()
    game = serializers.FloatField()
    linguistic = serializers.FloatField()
    social_skills = serializers.FloatField()
    behavior = serializers.FloatField()
    math = serializers.FloatField()
    in_group_behavior = serializers.FloatField()
    tact = serializers.FloatField()
    intra_verbal_skills = serializers.FloatField()
    fhk_difference = serializers.FloatField()
    echo = serializers.FloatField()
    reading = serializers.FloatField()
    writing = serializers.FloatField()
    summary = AggregatedByChildVBMAPPResultDetailSerializer()


class AggregatedByChildVBMAPPBaseSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="child.full_name")
    id = serializers.IntegerField(source="child_id")
    results = serializers.SerializerMethodField()

    class Meta:
        model = VBMAPP
        fields = ["color", "test_date", "full_name", "id", "results"]


class AggregatedByChildVBMAPPListSerializer(AggregatedByChildVBMAPPBaseSerializer):
    @swagger_serializer_method(serializer_or_field=AggregatedByChildVBMAPPResultListSerializer)
    def get_results(self, instance):
        vbmapp_service = VBMAPPService(instance)
        data = OrderedDict(
            level=vbmapp_service.calculate_vbmapp_metric(1, 2, 3),
            score=vbmapp_service.calculate_vbmapp_metric(
                instance.vbmappfirstlevel.points,
                instance.vbmappsecondlevel.points,
                instance.vbmappthirdlevel.points,
            ),
        )
        serializer = AggregatedByChildVBMAPPResultListSerializer(data)

        return serializer.data


class AggregatedByChildVBMAPPDetailSerializer(AggregatedByChildVBMAPPBaseSerializer):
    @swagger_serializer_method(serializer_or_field=VBMAPPDetailSerializer)
    def get_results(self, instance):
        vbmapp_service = VBMAPPService(instance)
        data: OrderedDict = vbmapp_service.calculate_vbmapp_columns_points()
        data["summary"] = OrderedDict(
            level=vbmapp_service.calculate_vbmapp_metric(1, 2, 3),
            first_level_points=instance.vbmappfirstlevel.points,
            second_level_points=instance.vbmappsecondlevel.points,
            third_level_points=instance.vbmappthirdlevel.points,
        )

        serializer = VBMAPPDetailSerializer(data)
        return serializer.data


class VBMAPPRadarChartSerializer(serializers.Serializer):
    month = serializers.IntegerField(min_value=1, max_value=12)
    session = serializers.SerializerMethodField(method_name="get_session")

    def get_session(self, instance: VBMAPP):
        print(instance.vbmappfirstlevel.points, instance.vbmappsecondlevel.points, instance.vbmappthirdlevel.points)
        vbmapp_service = VBMAPPService(instance)
        data = OrderedDict(
            level=vbmapp_service.calculate_vbmapp_metric(1, 2, 3),
            score=vbmapp_service.calculate_vbmapp_metric(
                instance.vbmappfirstlevel.points,
                instance.vbmappsecondlevel.points,
                instance.vbmappthirdlevel.points,
            ),
        )
        serializer = AggregatedByChildVBMAPPResultListSerializer(data)

        return serializer.data


class GroupVisitSerializer(serializers.ModelSerializer):
    def validate(self, attrs):
        child: Child = attrs.get("child")
        date = attrs.get("date")
        if child and date:
            if not child.group.created_at <= date <= child.group.graduated_at:
                raise serializers.ValidationError(
                    f"Дата посещения данной группы должна быть между {child.group.created_at} и {child.group.graduated_at}"
                )
        return attrs

    class Meta:
        model = GroupVisit
        fields = "__all__"


class GroupVisitListSerializer(serializers.Serializer):
    holidays = HolidaySerializer(many=True, read_only=True)
    results = GroupVisitSerializer(many=True, read_only=True)


class CountSerializer(serializers.Serializer):
    total = serializers.IntegerField()


class TestDateSerializer(serializers.Serializer):
    test_date = serializers.DateField(format="%Y-%m-%d")


class GroupTaskMarkSerializer(serializers.ModelSerializer):
    task = serializers.PrimaryKeyRelatedField(read_only=True)
    assignee = NotNestedUserSerializer(read_only=True)
    assigned_at = serializers.DateField(read_only=True)
    updated_at = serializers.DateField(read_only=True)

    def create(self, validated_data):
        validated_data["assignee"] = self.context["request"].user
        validated_data["task"] = self.context["task"]
        if validated_data["child"] not in self.context["request"].user.child_set.all():
            raise serializers.ValidationError({"child": "Можно выставлять оценки только своим детям"})
        if validated_data["child"].group != validated_data["task"].group:
            raise serializers.ValidationError({"child": "Ребенок не состоит в группе для которой это задание"})
        GroupTaskMark.objects.filter(task=validated_data["task"], child=validated_data["child"]).delete()
        return super(GroupTaskMarkSerializer, self).create(validated_data)

    class Meta:
        model = GroupTaskMark
        fields = "__all__"


class TaskFileSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskFile
        exclude = ("task", "event_task")

    def create(self, validated_data):
        validated_data["created_by"] = self.context["request"].user.specialist
        return super(TaskFileSerializer, self).create(validated_data)


class CreateTaskSerializer(serializers.ModelSerializer):
    taskfile_set = serializers.PrimaryKeyRelatedField(many=True, queryset=TaskFile.objects)

    class Meta:
        model = GroupTask
        exclude = ("assignee",)

    def create(self, validated_data):
        for file in validated_data["taskfile_set"]:
            if file.task is not None or file.event_task is not None:
                raise serializers.ValidationError({"taskfile_set": f"File with id={file.id} is already assigned"})

        validated_data["assignee"] = self.context["request"].user.specialist
        instance = super(CreateTaskSerializer, self).create(validated_data)
        return instance

    def update(self, instance: GroupTask, validated_data):
        for file in validated_data["taskfile_set"]:
            if file.task not in [None, instance] or file.event_task is not None:
                raise serializers.ValidationError({"taskfile_set": f"File with id={file.id} is already assigned"})
        return super(CreateTaskSerializer, self).update(instance, validated_data)


class GroupTaskSerializer(serializers.ModelSerializer):
    assignee = NotNestedSpecialistSerializer()
    taskfile_set = TaskFileSerializer(many=True, read_only=True)
    grouptaskmark_set = GroupTaskMarkSerializer(many=True, read_only=True)

    class Meta:
        model = GroupTask
        fields = "__all__"


class EventsSerializer(serializers.Serializer):
    weekday = serializers.IntegerField(max_value=6, min_value=0)
    start = serializers.DateTimeField()
    finish = serializers.DateTimeField()


class NotNestedCourseEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseEvent
        fields = "__all__"


class CourseEventSerializer(serializers.ModelSerializer):
    course = NotNestedCourseSerializer()

    class Meta:
        model = CourseEvent
        fields = "__all__"


class CourseTaskCreateSerializer(serializers.ModelSerializer):
    taskfile_set = serializers.PrimaryKeyRelatedField(many=True, queryset=TaskFile.objects)

    def create(self, validated_data):
        for file in validated_data["taskfile_set"]:
            if file.task is not None or file.event_task is not None:
                raise serializers.ValidationError({"taskfile_set": f"File with id={file.id} is already assigned"})

        instance = super(CourseTaskCreateSerializer, self).create(validated_data)
        return instance

    def update(self, instance: CourseEventTask, validated_data):
        for file in validated_data["taskfile_set"]:
            if file.event_task not in [None, instance] or file.task is not None:
                raise serializers.ValidationError({"taskfile_set": f"File with id={file.id} is already assigned"})
        return super(CourseTaskCreateSerializer, self).update(instance, validated_data)

    class Meta:
        model = CourseEventTask
        fields = "__all__"


class CourseTaskSerializer(serializers.ModelSerializer):
    taskfile_set = TaskFileSerializer(many=True, read_only=True)
    courseeventtaskmark_set = GroupTaskMarkSerializer(many=True, read_only=True)

    class Meta:
        model = CourseEventTask
        fields = "__all__"


class CourseEventWithTaskSerializer(CourseEventSerializer):
    courseeventtask_set = CourseTaskSerializer(many=True)


class CourseTaskMarkSerializer(serializers.ModelSerializer):
    task = serializers.PrimaryKeyRelatedField(read_only=True)
    assignee = NotNestedUserSerializer(read_only=True)
    assigned_at = serializers.DateField(read_only=True)
    updated_at = serializers.DateField(read_only=True)

    def create(self, validated_data):
        validated_data["assignee"] = self.context["request"].user
        validated_data["task"] = self.context["task"]
        if validated_data["child"] not in self.context["request"].user.child_set.all():
            raise serializers.ValidationError({"child": "Можно выставлять оценки только своим детям"})
        if validated_data["child"] not in validated_data["task"].course_event.course.attenders.all():
            raise serializers.ValidationError({"child": "Ребенок не состоит в курсе для которого это задание"})
        CourseEventTaskMark.objects.filter(task=validated_data["task"], child=validated_data["child"]).delete()
        return super(CourseTaskMarkSerializer, self).create(validated_data)

    class Meta:
        model = CourseEventTaskMark
        fields = "__all__"


class IndividualVisitSerializer(serializers.ModelSerializer):
    course_event = CourseEventSerializer()

    class Meta:
        model = IndividualVisit
        fields = "__all__"


class CreateIndividualVisitSerializer(serializers.ModelSerializer):
    class Meta:
        model = IndividualVisit
        fields = "__all__"

    def validate(self, data):
        course: Course = data["course_event"].course
        child = data["child"]
        if child not in course.attenders.all():
            raise serializers.ValidationError({"child": "Ребенок не является участником данного курса"})
        return data

    def create(self, validated_data):
        IndividualVisit.objects.filter(
            child=validated_data["child"], course_event=validated_data["course_event"]
        ).delete()
        return super(CreateIndividualVisitSerializer, self).create(validated_data)


class NotNestedLessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ("id", "title", "description", "is_individual", "start_date", "start_time", "finish_time")


class NotNestedLessonCommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = LessonComment
        exclude = ("lesson", "creator")


class LessonChangeSerializer(serializers.ModelSerializer):
    def validate(self, attrs):
        start_time, finish_time, start_date = attrs.get("start_time"), attrs.get("finish_time"), attrs.get("start_date")
        if start_time > finish_time:
            raise serializers.ValidationError("Неправильно указано время начала и конца")
        elif check_is_lesson_not_in_working_time(start_time, finish_time):
            raise serializers.ValidationError("Время проведения урока вне времени работы детского сада")
        elif self.context.get("request").user.role != BaseUserRole.SPECIALIST:
            raise serializers.ValidationError("Авторизованный пользователь не является специалистом")

        if attrs.get("is_individual"):
            if not attrs.get("child"):
                raise serializers.ValidationError(
                    "Вы должны выбрать ребенка или отметить, что это занятие не индивидуальное"
                )
        else:
            if not attrs.get("group"):
                raise serializers.ValidationError(
                    "Вы должны выбрать группу или отметить, что это занятие индивидуальное"
                )

        intersection_check_result = check_is_lesson_intersecting_existing_lessons(
            start_time,
            finish_time,
            start_date,
            group=attrs.get("group"),
            child=attrs.get("child"),
            specialist=self.context.get("request").user.specialist,
            updating_lesson=self.instance,
        )
        if intersection_check_result.get("is_intersecting"):
            raise serializers.ValidationError(intersection_check_result.get("message"))
        return attrs


class LessonCreateSerializer(LessonChangeSerializer):
    def create(self, validated_data):
        validated_data["specialist"] = self.context["request"].user.specialist
        return super(LessonCreateSerializer, self).create(validated_data)

    class Meta:
        model = Lesson
        exclude = ("specialist",)
        extra_kwargs = {"is_individual": {"required": True}}


class LessonUpdateSerializer(LessonChangeSerializer):
    class Meta:
        model = Lesson
        exclude = ("specialist",)
        extra_kwargs = {
            "title": {"required": False},
            "description": {"required": False},
            "start_date": {"required": False},
            "start_time": {"required": False},
            "finish_time": {"required": False},
            "educational_area": {"required": False},
        }


class LessonSerializer(serializers.ModelSerializer):
    group = GroupWithChildrenSerializer(read_only=True)
    child = NotNestedChildSimpleSerializer(read_only=True)
    specialist = NotNestedSpecialistShortSerializer(read_only=True)
    comments = NotNestedLessonCommentSerializer(read_only=True, many=True)
    educational_area = EducationalAreaSerializer(many=False, required=False)

    class Meta:
        model = Lesson
        fields = "__all__"

    def validate(self, attrs):
        return super(LessonSerializer, self).validate(attrs)


class HomeWorkSerializer(serializers.ModelSerializer):
    lesson = NotNestedLessonSerializer(read_only=True)

    class Meta:
        model = HomeWork
        fields = "__all__"


class HomeWorkCreateSerializer(serializers.ModelSerializer):
    def validate(self, attrs):
        return super(HomeWorkCreateSerializer, self).validate(attrs)

    def create(self, validated_data):
        return super(HomeWorkCreateSerializer, self).create(validated_data)

    class Meta:
        model = HomeWork
        fields = "__all__"


class HomeWorkMarkSerializer(serializers.ModelSerializer):
    class Meta:
        model = HomeWorkMark
        fields = "__all__"

    def validate(self, data):
        lesson: Lesson = data["course_event"].course
        if data["child"] != lesson.child:
            raise serializers.ValidationError({"child": "Ребенок не является участником данного урока"})
        return data

    def create(self, validated_data):
        # HomeWorkMark.objects.filter(child=validated_data["child"],
        #                                course_event=validated_data["course_event"]).delete()
        return super(HomeWorkMarkSerializer, self).create(validated_data)


class LessonCommentCreateSerializer(serializers.ModelSerializer):
    def create(self, validated_data):
        validated_data["creator"] = self.context["request"].user.specialist
        return super(LessonCommentCreateSerializer, self).create(validated_data)

    class Meta:
        model = LessonComment
        exclude = ("creator",)


class LessonCommentViewSerializer(serializers.ModelSerializer):
    creator = NotNestedSpecialistSmallSerializer(read_only=True)
    lesson = NotNestedLessonSerializer(read_only=True)

    class Meta:
        model = LessonComment
        fields = "__all__"


class DishSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dish
        fields = "__all__"


class MenuDishSerializer(DishSerializer):
    class Meta:
        model = Dish
        fields = ["id", "name"]


class MenuDishUpdateSerializer(MenuDishSerializer):
    id = serializers.IntegerField(required=False)


class MenuSerializer(serializers.ModelSerializer):
    class Meta:
        model = Menu
        fields = "__all__"


class MenuCreatingSerializer(MenuSerializer):
    dishes = MenuDishSerializer(many=True, required=False)

    def create(self, validated_data):
        dishes = validated_data.pop("dishes", None)
        menu = Menu.objects.create(**validated_data)

        if dishes:
            dish_objects = []
            for dish in dishes:
                dish_objects.append(Dish(**dish | {"menu": menu}))
            Dish.objects.bulk_create(dish_objects)

        return menu


class MenuUpdatingSerializer(MenuSerializer):
    dishes = MenuDishUpdateSerializer(many=True)

    def update(self, instance, validated_data):
        new_dishes = validated_data.pop("dishes", None)
        old_dishes = {dish.id: dish for dish in instance.dishes.all()}

        for_create, for_update, not_for_delete = [], [], []
        for new_dish in new_dishes:
            if not new_dish.get("id"):
                for_create.append(Dish(**new_dish | {"menu": instance}))
            else:
                not_for_delete.append(new_dish["id"])
                dish = old_dishes[new_dish["id"]]
                dish.name = new_dish["name"]
                for_update.append(dish)

        instance.dishes.exclude(id__in=not_for_delete).delete()
        Dish.objects.bulk_create(for_create)
        Dish.objects.bulk_update(for_update, fields=("name",))

        return instance


class ReportSerializer(serializers.Serializer):
    date = serializers.DateField()
    visits_count = serializers.IntegerField(min_value=0)
    missing_count = serializers.IntegerField(min_value=0)
    menu = MenuCreatingSerializer(many=True)
    events = EventWithoutUserSerializer(many=True)


class GroupAttendanceAggregatedByDateStatisticsSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    percentage = PercentField(min_value=0, max_value=1)


class GroupAttendanceAggregatedByDateListSerializer(serializers.Serializer):
    date = serializers.DateField()
    total = serializers.IntegerField()
    attended = GroupAttendanceAggregatedByDateStatisticsSerializer()
    not_attended = GroupAttendanceAggregatedByDateStatisticsSerializer()


class GroupAttendanceAggregatedByDateRetrieveSerializer(
    serializers.ModelSerializer, GroupAttendanceAggregatedByDateListSerializer
):
    class Meta:
        model = Group
        fields = ("id", "name", "date", "total", "attended", "not_attended")


class ImageCompressingSerializer(serializers.Serializer):
    url = serializers.URLField()
    image = serializers.ImageField(read_only=True)

    def validate(self, attrs):
        image = get_compressed_image(attrs.get("url"))
        if not image:
            raise serializers.ValidationError({"url": "Ссылка не ведет к валидному изображнию"})

        return attrs | {"image": image}
