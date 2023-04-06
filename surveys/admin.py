from django.contrib import admin

# Register your models here.
from surveys.models import Survey, SurveyResult


@admin.register(Survey)
class SurveyAdmin(admin.ModelAdmin):
    list_display = ('title', 'place', 'url', 'is_active')


@admin.register(SurveyResult)
class SurveyResultAdmin(admin.ModelAdmin):
    fields = ("user", "child", "interpretation_results", "created_at", "session_id", "survey")
    list_display = ("user", "child", "interpretation_results", "created_at", "session_id", "survey")
    search_fields = ("child", "survey", "created_at")
    list_filter = ("child", "survey", "created_at")

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False
