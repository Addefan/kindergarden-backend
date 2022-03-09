import datetime
from typing import List

import requests
from django.db import models

# Create your models here.
from django.db.models import Q

from kindergarten.models import Group, Course


class Holiday(models.Model):
    class Type(models.TextChoices):
        GLOBAL = 'global', 'Весь садик'  # Sat, Sun or global reasons
        GROUP_ONLY = 'group', 'Только у группы'  # isolation and others
        COURSE_ONLY = 'course', 'Только у курса'  # if specialist got sick

    date = models.DateField(verbose_name='Дата выходного дня', unique=True)
    type = models.CharField(max_length=6, choices=Type.choices, verbose_name='Тип выходного дня')
    course = models.ForeignKey('kindergarten.Course', null=True, blank=True, on_delete=models.CASCADE,
                               verbose_name='Курс')
    group = models.ForeignKey('kindergarten.Group', null=True, blank=True, on_delete=models.CASCADE,
                              verbose_name='Группа')
    description = models.TextField(null=True, blank=True, verbose_name='Описание')

    @classmethod
    def holidays_for_group(cls, group: Group):
        return cls.objects.filter(Q(type=cls.Type.GLOBAL) | Q(type=cls.Type.GROUP_ONLY, group=group))

    @classmethod
    def holidays_for_course(cls, course: Course):
        return cls.objects.filter(Q(type=cls.Type.GLOBAL) | Q(type=cls.Type.COURSE_ONLY, course=course))

    class Meta:
        verbose_name = "Выходной"
        verbose_name_plural = "Выходные"

    @classmethod
    def auto_parse_holidays(cls) -> bool:
        try:
            response = requests.get(
                f"http://xmlcalendar.ru/data/ru/{datetime.datetime.now().year}/calendar.json").json()
            holidays: List[Holiday] = list()
            for month in response['months']:
                for day in month["days"].split(','):
                    if day[-1] == "*":
                        continue
                    date = datetime.datetime(year=response['year'], month=month["month"], day=int(day))
                    holidays.append(
                        Holiday(
                            type=cls.Type.GLOBAL,
                            date=date,
                            description='Суббота' if date.weekday() == 5
                            else 'Воскресенье' if date.weekday() == 6
                            else 'Праздничный день'
                        )
                    )
            Holiday.objects.bulk_create(holidays)
            print(holidays)
            return True
        except Exception as e:
            return False
