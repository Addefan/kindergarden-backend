from django.contrib import admin

from children.models import Child
from kindergarten import models


@admin.register(
    models.VBMAPP,
    models.VbmappFirstLevel,
    models.VbmappSecondLevel,
    models.VbmappThirdLevel,
    models.Course,
    models.IndividualVisit,
    models.GroupVisit,
)
class VbmappAdmin(admin.ModelAdmin):
    pass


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
