from django.contrib import admin

# Register your models here.
from yandexforms.models import Form, Answer


@admin.register(Form, Answer)
class JsonAnswerAdmin(admin.ModelAdmin):
    pass