import datetime

from django.core.exceptions import ObjectDoesNotExist
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models, IntegrityError
from django.db.models import Q
from django_cte import CTEManager


class Group(models.Model):
    logo = models.ImageField(null=True, blank=True, upload_to="kindergarten/group_logos", verbose_name="Логотип")
    name = models.CharField(max_length=255, verbose_name="Название")
    specialists = models.ManyToManyField(
        "staff.Specialist", blank=True, verbose_name="Специалисты, работающие с группой"
    )
    created_at = models.DateField(blank=True, verbose_name="Дата начала обучения")
    graduated_at = models.DateField(blank=True, verbose_name="Дата выпуска")

    class Meta:
        verbose_name = "Группа"
        verbose_name_plural = "Группы"

    def save(self, force_insert=False, force_update=False, using=None, update_fields=None):
        cnt = 0
        if self.id is not None:
            cnt = 1

        if self.created_at is None:
            self.created_at = datetime.datetime.today().date() - datetime.timedelta(hours=3)  # на 3 часа вперед идет

        if self.graduated_at is None or self.graduated_at <= self.created_at:
            self.graduated_at = self.created_at + datetime.timedelta(days=1)

        if (
            Group.objects.filter(
                Q(created_at__lte=self.created_at, graduated_at__gt=self.created_at)
                | Q(created_at__lte=self.graduated_at, graduated_at__gt=self.graduated_at),
                name=self.name,
            ).count()
            > cnt
        ):
            raise IntegrityError(
                f"Group with name={self.name} already exists in ({self.created_at};{self.graduated_at}) timeline"
            )
        else:
            return super(Group, self).save(force_insert, force_update, using, update_fields)

    def __str__(self):
        return f"Группа {self.name}"


class GroupVisit(models.Model):
    child = models.ForeignKey(
        "children.Child", on_delete=models.CASCADE, verbose_name="Ребенок", related_name="group_visits"
    )
    date = models.DateField(verbose_name="Дата")
    status = models.CharField(max_length=2, verbose_name="Статус")

    class Meta:
        verbose_name = "Посещение"
        verbose_name_plural = "Посещения"

    def __str__(self):
        return f"Пропуск занятия в группе [{self.child}, {self.date}, {self.status}]"


class IndividualVisit(models.Model):
    child = models.ForeignKey("children.Child", on_delete=models.CASCADE, verbose_name="Ребенок")
    course_event = models.ForeignKey("CourseEvent", on_delete=models.CASCADE, verbose_name="Курс")
    status = models.CharField(max_length=2, verbose_name="Статус")

    class Meta:
        verbose_name = "Индивидуальное посещение"
        verbose_name_plural = "Индивидуальные посещения"

    def __str__(self):
        return f"Пропуск занятия [{self.child.credentials}, {self.course_event.start.date()},{self.status}]"


class Course(models.Model):
    title = models.CharField(max_length=255, verbose_name="Название")
    description = models.TextField(verbose_name="Описание")
    specialist = models.ForeignKey(
        "staff.Specialist", on_delete=models.CASCADE, verbose_name="Преподаватель", related_name="courses"
    )
    attenders = models.ManyToManyField("children.Child", verbose_name="Участники")
    start_date = models.DateField(verbose_name="Дата начала")
    finish_date = models.DateField(verbose_name="Дата завершения")

    class Meta:
        verbose_name = "Курс"
        verbose_name_plural = "Курсы"

    def __str__(self):
        return f"Курс {self.title} [{self.specialist.credentials}]"

    def save(self, force_insert=False, force_update=False, using=None, update_fields=None):
        result = super(Course, self).save(force_insert, force_update, using, update_fields)
        from kindergarten.tasks import create_events

        create_events.delay(self.id)
        return result


class VbmappFirstLevel(models.Model):
    vbmapp = models.OneToOneField("VBMAPP", on_delete=models.CASCADE)
    min_max = [MinValueValidator(0), MaxValueValidator(2048)]
    mand = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Манд")
    tact = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Такт")
    behavior = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Поведение слушателя")
    visual_perception = models.PositiveSmallIntegerField(
        default=0, validators=min_max, verbose_name="Визуальное восприятие"
    )
    game = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Игра")
    social_skills = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Социальные навыки")
    imitation = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Имитация")
    echo = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Эхо")
    spontaneous_vocal_behavior = models.PositiveSmallIntegerField(
        default=0, validators=min_max, verbose_name="Спонтанное вокальное поведение"
    )

    @property
    def points(self):
        return (
            sum(
                [
                    bin(i).count("1")
                    for i in [
                        self.mand,
                        self.tact,
                        self.behavior,
                        self.visual_perception,
                        self.game,
                        self.social_skills,
                        self.imitation,
                        self.echo,
                        self.spontaneous_vocal_behavior,
                    ]
                ]
            )
            / 2
        )

    class Meta:
        verbose_name = "Первый уровень VB-MAPP"
        verbose_name_plural = "Первые уровни VB-MAPP"

    def __str__(self):
        return f"Первый уровень VB-MAPP [{self.vbmapp.id}]"


class VbmappSecondLevel(models.Model):
    vbmapp = models.OneToOneField("VBMAPP", on_delete=models.CASCADE)
    min_max = [MinValueValidator(0), MaxValueValidator(2048)]
    mand = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Манд")
    tact = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Такт")
    behavior = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Поведение слушателя")
    visual_perception = models.PositiveSmallIntegerField(
        default=0, validators=min_max, verbose_name="Визуальное восприятие"
    )
    game = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Игра")
    social_skills = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Социальные навыки")
    imitation = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Имитация")
    fhk_difference = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Различение по ФХК")
    intra_verbal_skills = models.PositiveSmallIntegerField(
        default=0, validators=min_max, verbose_name="Интра-вербальные навыки"
    )
    in_group_behavior = models.PositiveSmallIntegerField(
        default=0, validators=min_max, verbose_name="Поведение в группе"
    )
    linguistic = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Лингвистика")

    class Meta:
        verbose_name = "Второй уровень VB-MAPP"
        verbose_name_plural = "Вторые уровни VB-MAPP"

    @property
    def points(self):
        return (
            sum(
                [
                    bin(i).count("1")
                    for i in [
                        self.mand,
                        self.tact,
                        self.behavior,
                        self.visual_perception,
                        self.game,
                        self.social_skills,
                        self.imitation,
                        self.fhk_difference,
                        self.intra_verbal_skills,
                        self.in_group_behavior,
                        self.linguistic,
                    ]
                ]
            )
            / 2
        )

    def __str__(self):
        return f"Второй уровень VB-MAPP [{self.vbmapp.id}]"


class VbmappThirdLevel(models.Model):
    vbmapp = models.OneToOneField("VBMAPP", on_delete=models.CASCADE)
    min_max = [MinValueValidator(0), MaxValueValidator(2048)]
    mand = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Манд")
    tact = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Такт")
    behavior = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Поведение слушателя")
    visual_perception = models.PositiveSmallIntegerField(
        default=0, validators=min_max, verbose_name="Визуальное восприятие"
    )
    game = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Игра")
    social_skills = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Социальные навыки")
    reading = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Чтение")
    writing = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Письмо")
    fhk_difference = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Различение по ФХК")
    intra_verbal_skills = models.PositiveSmallIntegerField(
        default=0, validators=min_max, verbose_name="Интра-вербальные навыки"
    )
    in_group_behavior = models.PositiveSmallIntegerField(
        default=0, validators=min_max, verbose_name="Поведение в группе"
    )
    linguistic = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Лингвистика")
    math = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Математика")

    @property
    def points(self):
        return (
            sum(
                [
                    bin(i).count("1")
                    for i in [
                        self.mand,
                        self.tact,
                        self.behavior,
                        self.visual_perception,
                        self.game,
                        self.social_skills,
                        self.reading,
                        self.writing,
                        self.fhk_difference,
                        self.intra_verbal_skills,
                        self.in_group_behavior,
                        self.linguistic,
                        self.math,
                    ]
                ]
            )
            / 2
        )

    class Meta:
        verbose_name = "Третий уровень VB-MAPP"
        verbose_name_plural = "Третьи уровни VB-MAPP"

    def __str__(self):
        return f"Третий уровень VB-MAPP [{self.vbmapp.id}]"


class VBMAPP(models.Model):
    objects = CTEManager()
    child = models.ForeignKey("children.Child", on_delete=models.CASCADE, verbose_name="Ребенок")
    child_age = models.PositiveSmallIntegerField(verbose_name="Возраст при тестировании", null=True)
    test_date = models.DateField(verbose_name="Дата проведения")
    color = models.CharField(max_length=7, verbose_name="Цвет")  # e.g. #000000
    tester = models.ForeignKey("staff.Specialist", on_delete=models.CASCADE, verbose_name="Тестирующий")

    @property
    def points(self):
        points = 0
        try:
            points += VbmappFirstLevel.objects.get(vbmapp=self).points
            points += VbmappSecondLevel.objects.get(vbmapp=self).points
            points += VbmappThirdLevel.objects.get(vbmapp=self).points
        except ObjectDoesNotExist:
            pass
        finally:
            return points

    class Meta:
        verbose_name = "VB-MAPP"
        verbose_name_plural = "VB-MAPPs"

    def __str__(self):
        return f"VB-MAPP [{self.child.credentials}, {self.color}]"


class GroupTask(models.Model):
    group = models.ForeignKey("Group", on_delete=models.CASCADE, verbose_name="Группа")
    date = models.DateField(verbose_name="Дата задания")
    title = models.CharField(max_length=255, verbose_name="Название")
    description = models.TextField(verbose_name="Содержание задания")
    assigned_at = models.DateField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateField(auto_now=True, verbose_name="Дата обновления")
    assignee = models.ForeignKey(
        "staff.Specialist", null=True, blank=True, on_delete=models.SET_NULL, verbose_name="Кем задано"
    )

    class Meta:
        verbose_name = "Задание для группы"
        verbose_name_plural = "Задания для групп"

    def __str__(self):
        return f"Задание [{self.group}, {self.date}]"


class TaskFile(models.Model):
    task = models.ForeignKey("GroupTask", on_delete=models.CASCADE, verbose_name="Задание", null=True, blank=True)
    event_task = models.ForeignKey(
        "CourseEventTask", on_delete=models.CASCADE, verbose_name="Задание", null=True, blank=True
    )
    file = models.FileField(upload_to="group_tasks/", verbose_name="Приложение")
    created_by = models.ForeignKey("staff.Specialist", on_delete=models.SET_NULL, null=True, blank=True)
    added_at = models.DateField(auto_now_add=True)

    class Meta:
        verbose_name = "Приложение к заданию"
        verbose_name_plural = "Приложения к заданиям"


class GroupTaskMark(models.Model):
    task = models.ForeignKey("GroupTask", on_delete=models.CASCADE, verbose_name="Задание")
    mark = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)], verbose_name="Оценка"
    )
    commentary = models.TextField(verbose_name="Комментарий к оценке", null=True, blank=True)
    child = models.ForeignKey(
        "children.Child", on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Ребенок"
    )
    assignee = models.ForeignKey(
        "users.BaseUser", on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Кем поставлено"
    )
    assigned_at = models.DateField(auto_now_add=True, verbose_name="Дата создания")

    class Meta:
        verbose_name = "Оценка группового задания"
        verbose_name_plural = "Оценки групповых заданий"
        unique_together = ("task", "child")


class CourseTimetableEvent(models.Model):
    class Weekday(models.TextChoices):
        MONDAY = "0", "Понедельник"
        TUESDAY = "1", "Вторник"
        WEDNESDAY = "2", "Среда"
        THURSDAY = "3", "Четверг"
        FRIDAY = "4", "Пятница"
        SATURDAY = "5", "Суббота"
        SUNDAY = "6", "Воскресенье"

    course = models.ForeignKey("Course", on_delete=models.CASCADE, verbose_name="Курс", related_name="timetable_events")
    weekday = models.CharField(max_length=1, choices=Weekday.choices, verbose_name="День недели")
    start_time = models.TimeField(verbose_name="Дата начала")
    end_time = models.TimeField(verbose_name="Дата конца")

    class Meta:
        ordering = ("course", "start_time", "end_time")

    def save(self, force_insert=False, force_update=False, using=None, update_fields=None):
        result = super(CourseTimetableEvent, self).save(force_insert, force_update, using, update_fields)
        from kindergarten.tasks import create_events

        create_events.delay(self.course.id)
        return result

    def delete(self, *args, **kwargs):
        result = super(CourseTimetableEvent, self).delete(*args, **kwargs)
        from kindergarten.tasks import create_events

        create_events.delay(self.course.id)
        return result


class CourseEvent(models.Model):
    course = models.ForeignKey("Course", on_delete=models.CASCADE, verbose_name="Курс")
    start = models.DateTimeField(verbose_name="Дата и время начала")
    end = models.DateTimeField(verbose_name="Дата и время конца")

    class Meta:
        verbose_name = "Занятие"
        verbose_name_plural = "Занятия"

    def __str__(self):
        return f"Занятие по {self.course.title}, {self.start} - {self.end}"


class CourseEventTask(models.Model):
    course_event = models.ForeignKey("CourseEvent", on_delete=models.CASCADE, verbose_name="Курс")
    title = models.CharField(max_length=255, verbose_name="Название")
    description = models.TextField(verbose_name="Содержание задания")
    assigned_at = models.DateField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateField(auto_now=True, verbose_name="Дата обновления")

    class Meta:
        verbose_name = "Домашнее задание курса"
        verbose_name_plural = "Домашние задания курсов"

    def __str__(self):
        return f"Задание на занятие {self.course_event.id}"


class CourseEventTaskMark(models.Model):
    task = models.ForeignKey("CourseEventTask", on_delete=models.CASCADE, verbose_name="Задание")
    mark = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)], verbose_name="Оценка"
    )
    commentary = models.TextField(verbose_name="Комментарий к оценке", null=True, blank=True)
    child = models.ForeignKey(
        "children.Child", on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Ребенок"
    )
    assignee = models.ForeignKey(
        "users.BaseUser", on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Кем поставлено"
    )
    assigned_at = models.DateField(auto_now_add=True, verbose_name="Дата создания")

    class Meta:
        verbose_name = "Оценка задания курса"
        verbose_name_plural = "Оценки заданий курсов"
        unique_together = ("task", "child")

    def __str__(self):
        return f"Оценка за задание{self.task.title}f"


class Lesson(models.Model):
    title = models.CharField(max_length=255, verbose_name="Название")
    description = models.TextField(verbose_name="Описание")
    specialist = models.ForeignKey(
        "staff.Specialist", on_delete=models.SET_NULL, verbose_name="Преподаватель", null=True, related_name="lessons"
    )
    is_individual = models.BooleanField(verbose_name="Индивидуальное ли занятие", default=True)
    start_date = models.DateField(verbose_name="Дата начала")
    start_time = models.TimeField(verbose_name="Время начала")
    finish_time = models.TimeField(verbose_name="Время завершения")

    created_at = models.DateTimeField(verbose_name="Время создания", auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name="Время изменения", auto_now=True)

    educational_area = models.ForeignKey(
        "EducationalArea", related_name="lessons", null=False, on_delete=models.CASCADE
    )
    group = models.ForeignKey(
        "Group", on_delete=models.CASCADE, related_name="lessons", null=True, verbose_name="Группа"
    )
    child = models.ForeignKey(
        "children.Child", on_delete=models.CASCADE, related_name="lessons", null=True, verbose_name="Ребенок"
    )


class EducationalArea(models.Model):
    title = models.CharField(max_length=255, verbose_name="Название", null=False)

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "образовательная область"
        verbose_name_plural = "образовательные области"


class OrganizedEducationalActivity(models.Model):
    title = models.CharField(max_length=255, verbose_name="Название", null=False)
    theme = models.CharField(max_length=255, verbose_name="Тема", null=False)
    purpose = models.TextField(verbose_name="Цель", null=False)
    literature = models.TextField(verbose_name="Литература", null=False)

    lesson = models.ForeignKey(
        "Lesson", related_name="organized_educational_activities", on_delete=models.DO_NOTHING, null=False
    )


class HomeWork(models.Model):
    lesson = models.ForeignKey("Lesson", related_name="home_work", on_delete=models.CASCADE)
    title = models.CharField(max_length=255, verbose_name="Название")
    description = models.TextField(verbose_name="Описание", null=True, blank=True)

    created_at = models.DateTimeField(verbose_name="Время создания", auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name="Время изменения", auto_now=True)


class HomeWorkMark(models.Model):
    home_work = models.ForeignKey("Lesson", related_name="home_work_mark", on_delete=models.CASCADE)
    mark = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)], verbose_name="Оценка"
    )
    commentary = models.TextField(verbose_name="Комментарий к оценке", null=True, blank=True)
    child = models.ForeignKey(
        "children.Child",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Ребенок",
        related_name="home_work_marks",
    )

    created_at = models.DateTimeField(verbose_name="Время создания", auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name="Время изменения", auto_now=True)


class LessonComment(models.Model):
    lesson = models.ForeignKey("Lesson", related_name="comments", on_delete=models.CASCADE)
    creator = models.ForeignKey("staff.Specialist", on_delete=models.CASCADE, verbose_name="Создатель комментария")
    text = models.TextField(null=False, blank=False)
    is_internal = models.BooleanField()

    created_at = models.DateTimeField(verbose_name="Время создания", auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name="Время изменения", auto_now=True)

    class Meta:
        verbose_name = "Комментарий к уроку"
        verbose_name_plural = "Комментарии к урокам"


class GroupAbsence(models.Model):
    child = models.ForeignKey(
        "children.Child", on_delete=models.CASCADE, verbose_name="Ребенок", related_name="group_absence"
    )
    date = models.DateField(verbose_name="Дата")
    reasons = models.CharField(max_length=127, verbose_name="Причины")

    class Meta:
        verbose_name = "Причина отсутствия"
        verbose_name_plural = "Причины отсутствия"

    def __str__(self):
        return f"Причина отсутствия на занятии в группе [{self.child}, {self.date}, {self.reasons}]"


class Menu(models.Model):
    date = models.DateField()


class Dish(models.Model):
    name = models.CharField(max_length=127)
    menu = models.ForeignKey(Menu, on_delete=models.CASCADE, related_name="dishes")
