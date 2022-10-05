from django.contrib import admin

# Register your models here.
from surveys.models import Survey


@admin.register(Survey)
class SurveyAdmin(admin.ModelAdmin):
    list_display = ('title', 'place', 'url', 'is_active')
