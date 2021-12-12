from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


# Create your models here.

class VisitStatus(models.TextChoices):
    ATTENDED = '+', "Attended"
    HOLIDAY = 'В', "Holiday"
    UNKNOWN_REASON = 'НП', 'Not attended with unknown reason'
    KNOWN_REASON = 'УП', 'Not attended with known reason'

class Group(models.Model):
    #  to be extended
    logo = models.ImageField(upload_to="kindergarten/group_logos")
    name = models.CharField(max_length=255)
    created_at = models.DateField()
    graduated_at = models.DateField()


class GroupVisit(models.Model):
    child = models.ForeignKey("children.Child", on_delete=models.CASCADE)
    date = models.DateField()
    status = models.CharField(max_length=2, choices=VisitStatus.choices)


class IndividualVisit(models.Model):
    child = models.ForeignKey('children.Child', on_delete=models.CASCADE)
    course = models.ForeignKey('Course', on_delete=models.CASCADE)
    date = models.DateField()
    status = models.CharField(max_length=2, choices=VisitStatus.choices)


class Course(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    specialist = models.ForeignKey("staff.Specialist", on_delete=models.CASCADE)
    attenders = models.ManyToManyField('children.Child')
    start_date = models.DateField()
    finish_date = models.DateField()


class VbmappFirstLevel(models.Model):
    min_max = [MinValueValidator(0), MaxValueValidator(2048)]
    mand = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Манд")
    tact = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Такт")
    behavior = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Поведение слушателя")
    visual_perception = \
        models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Визуальное восприятие")
    game = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Игра")
    social_skills = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Социальные навыки")
    imitation = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Имитация")
    echo = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Эхо")
    spontaneous_vocal_behavior = \
        models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Спонтанное вокальное поведение")


class VbmappSecondLevel(models.Model):
    min_max = [MinValueValidator(0), MaxValueValidator(2048)]
    mand = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Манд")
    tact = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Такт")
    behavior = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Поведение слушателя")
    visual_perception = \
        models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Визуальное восприятие")
    game = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Игра")
    social_skills = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Социальные навыки")
    imitation = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Имитация")
    echo = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Эхо")
    fhk_difference = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Различение по ФХК")
    intra_verbal_skills = models.PositiveSmallIntegerField(default=0, validators=min_max,
                                                           verbose_name="Интра-вербальные навыки")
    linguistic = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Лингвистика")


class VbmappThirdLevel(models.Model):
    min_max = [MinValueValidator(0), MaxValueValidator(2048)]
    mand = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Манд")
    tact = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Такт")
    behavior = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Поведение слушателя")
    visual_perception = \
        models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Визуальное восприятие")
    game = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Игра")
    social_skills = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Социальные навыки")
    reading = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Чтение")
    writing = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Письмо")
    fhk_difference = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Различение по ФХК")
    intra_verbal_skills = \
        models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Интра-вербальные навыки")
    in_group_behavior = \
        models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Поведение в группе")
    linguistic = models.PositiveSmallIntegerField(default=0, validators=min_max, verbose_name="Лингвистика")


class VBMAPP(models.Model):
    child = models.ForeignKey("children.Child", on_delete=models.CASCADE)
    child_age = models.PositiveSmallIntegerField()
    test_date = models.DateField()
    color = models.CharField(max_length=7)  # e.g. #000000
    tester = models.ForeignKey("staff.Specialist", on_delete=models.CASCADE)
    first_level = models.OneToOneField("VbmappFirstLevel", null=True, blank=True, on_delete=models.SET_NULL)
    second_level = models.OneToOneField("VbmappSecondLevel", null=True, blank=True, on_delete=models.SET_NULL)
    third_level = models.OneToOneField("VbmappThirdLevel", null=True, blank=True, on_delete=models.SET_NULL)

    @property
    def balls(self):
        # TODO: implement balls measurement
        return 0
