import datetime
from typing import List

import requests
from django.db import models

# Create your models here.
from django.db.models import Q

from kindergarten.models import Group, Course


class Holiday(models.Model):
    date = models.DateField(verbose_name="Дата выходного дня", unique=True)
    description = models.TextField(null=True, blank=True, verbose_name="Описание")

    class Meta:
        verbose_name = "Выходной"
        verbose_name_plural = "Выходные"

    @classmethod
    def auto_parse_holidays(cls) -> bool:
        try:
            response = requests.get(
                f"http://xmlcalendar.ru/data/ru/{datetime.datetime.now().year}/calendar.json"
            ).json()
            holidays: List[Holiday] = list()
            for month in response["months"]:
                for day in month["days"].split(","):
                    if day[-1] == "*":
                        continue
                    if day[-1] == "+":
                        day = day[:-1]
                    date = datetime.datetime(year=response["year"], month=month["month"], day=int(day))
                    holidays.append(
                        Holiday(
                            date=date,
                            description="Суббота"
                            if date.weekday() == 5
                            else "Воскресенье"
                            if date.weekday() == 6
                            else "Праздничный день",
                        )
                    )
            Holiday.objects.bulk_create(holidays)
            print(holidays)
            return True
        except Exception as e:
            return False
