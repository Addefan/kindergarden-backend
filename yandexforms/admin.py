from django.contrib import admin

# Register your models here.
from yandexforms.models import JsonAnswerModel


@admin.register(JsonAnswerModel)
class JsonAnswerAdmin(admin.ModelAdmin):
    pass