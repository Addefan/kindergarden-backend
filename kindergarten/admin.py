from django.contrib import admin
from django.template.loader import render_to_string
from django.utils.html import format_html

from children.models import Child
from core.utils.admin_utils import get_model_change
from kindergarten import models
from kindergarten.models import Course, Group


class TimetableInline(admin.TabularInline):
    model = models.CourseTimetableEvent
    ordering = ('weekday', 'start_time', 'end_time')
    extra = 1


@admin.register(models.Course, )
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'get_specialist', 'start_date', 'finish_date')
    inlines = [TimetableInline]
    filter_horizontal = ('attenders',)

    @admin.display(description="Место работы")
    def get_specialist(self, obj: models.Course):
        return format_html(f"{obj.specialist.credentials}")


class GroupTaskMarkInline(admin.TabularInline):
    model = models.GroupTaskMark
    extra = 0
    fields = ('child', 'mark', 'assignee')

    def has_add_permission(self, request, obj):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class TaskFileInline(admin.TabularInline):
    model = models.TaskFile
    extra = 0

    def has_add_permission(self, request, obj):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(models.GroupTask)
class GroupTaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'group', 'date', 'assignee')
    inlines = [GroupTaskMarkInline, TaskFileInline]


class ChildInline(admin.TabularInline):
    model = Child
    extra = 0
    fields = ('first_name', 'last_name', 'patronymic')
    show_change_link = True

    def has_add_permission(self, request, obj):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(models.Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at', 'graduated_at',)
    inlines = [ChildInline, ]
    search_fields = ('name',)
    list_filter = ('created_at', 'graduated_at')
    filter_horizontal = ('specialists',)
