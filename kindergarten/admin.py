from django.contrib import admin
from django.utils.html import format_html

from children.models import Child
from core.utils.admin_utils import get_model_change
from kindergarten import models


@admin.register(models.CourseEventTask)
class CourseEventTaskAdmin(admin.ModelAdmin):
    list_display = ("course_event", "title", "description", "assigned_at", "updated_at")


@admin.register(models.CourseEvent)
class CourseEventAdmin(admin.ModelAdmin):
    list_display = ("course", "start", "end")


class TimetableInline(admin.TabularInline):
    model = models.CourseTimetableEvent
    ordering = ("weekday", "start_time", "end_time")
    extra = 1


@admin.register(
    models.Course,
)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "get_specialist", "get_attenders_links", "start_date", "finish_date")
    inlines = [TimetableInline]
    filter_horizontal = ("attenders",)

    @admin.display(description="Преподаватель курса")
    def get_specialist(self, obj: models.Course):
        return format_html(f"<a href={get_model_change(obj.specialist)}>{obj.specialist.credentials}</a>")

    @admin.display(description="Участники курса")
    def get_attenders_links(self, obj: models.Course):
        children = [f"<a href={get_model_change(child)}>{child.credentials}</a>" for child in obj.attenders.all()]
        return format_html("</br>".join(children[:3]) + (f"и еще {len(children) - 3}" if len(children) > 3 else ""))


class GroupTaskMarkInline(admin.TabularInline):
    model = models.GroupTaskMark
    extra = 0
    fields = ("child", "mark", "assignee")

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
    list_display = ("title", "group", "date", "assignee")
    inlines = [GroupTaskMarkInline, TaskFileInline]


class ChildInline(admin.TabularInline):
    model = Child
    extra = 0
    fields = ("first_name", "last_name", "patronymic")
    show_change_link = True

    def has_add_permission(self, request, obj):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(models.Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "created_at",
        "graduated_at",
    )
    inlines = [
        ChildInline,
    ]
    search_fields = ("name",)
    list_filter = ("created_at", "graduated_at")
    filter_horizontal = ("specialists",)


@admin.register(models.VBMAPP)
class GroupAdmin(admin.ModelAdmin):
    fields = ("child", "child_age", "test_date", "color", "tester", "get_points")
    list_display = ("child", "child_age", "test_date", "color", "tester", "get_points")
    search_fields = ("child", "test_date")
    list_filter = ("child", "test_date")

    @admin.display(description="Баллы учащегося")
    def get_points(self, obj: models.VBMAPP):
        return obj.points

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(models.EducationalArea)
class EducationalAreaAdmin(admin.ModelAdmin):
    pass
