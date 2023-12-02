from datetime import datetime

from django.contrib import admin
from django.db import IntegrityError
from django.utils.html import format_html
from import_export import resources
from import_export.admin import ImportExportModelAdmin

from children import models
from core.utils.admin_utils import get_model_change
from kindergarten.models import Group


class ChildResource(resources.ModelResource):
    class Meta:
        model = models.Child
        fields = (
            "first_name",
            "last_name",
            "patronymic",
            "birthdate",
            "group__name",
        )

        import_id_fields = ("first_name", "last_name", "patronymic", "group__name")

    def get_import_id_fields(self):
        result = super(ChildResource, self).get_import_id_fields()
        return result

    def get_fields(self, **kwargs):
        result = super(ChildResource, self).get_fields(**kwargs)
        return result

    def get_import_fields(self):
        result = super(ChildResource, self).get_import_fields()
        return result

    def get_or_init_instance(self, instance_loader, row):
        instance, boolean = super(ChildResource, self).get_or_init_instance(instance_loader, row)
        try:
            today = datetime.now().date()
            instance.group = Group.objects.get(name=row["group__name"], graduated_at__gt=today)
            return instance, boolean
        except Exception as e:
            raise IntegrityError(f"No active group with name={row['group__name']} was found")


@admin.register(models.Application)
class ApplicationAdmin(admin.ModelAdmin):  # TODO: override admin change status to approved confirms all parents
    list_display = ("child", "colored_status", "start_study_at", "additional")
    fields = ("child", "is_special_environ", "is_adapted_study", "start_study_at")

    @admin.display(description="Дополнительная информация")
    def additional(self, obj: models.Application):
        needs = [
            obj._meta.get_field(i).verbose_name for i in ["is_special_environ", "is_adapted_study"] if getattr(obj, i)
        ]
        return format_html(f"<p>{'</br>'.join(needs)}</p>")

    @admin.display(description="Дополнительная информация")
    def colored_status(self, obj: models.Application):
        colors = {
            "on_approval": "None",
            "approved": "green",
            "declined": "red",
        }
        return format_html(f"<p style='color: {colors[obj.status]}'>{obj.get_status_display()}</p>")


class AnamnesisInline(admin.StackedInline):
    model = models.Anamnesis
    extra = 0


class MedicalDataInline(admin.StackedInline):
    model = models.MedicalData
    extra = 0


class BirthCertificateInline(admin.StackedInline):
    model = models.BirthCertificate
    extra = 0


@admin.register(models.Child)
class ChildAdmin(ImportExportModelAdmin):
    resource_class = ChildResource
    list_display = ("display_credentials", "display_user", "display_group", "birthdate")
    search_fields = (
        "first_name",
        "last_name",
        "patronymic",
        "user__first_name",
        "user__last_name",
        "user__patronymic",
        "group__name",
        "birthdate",
    )

    inlines = [AnamnesisInline, MedicalDataInline, BirthCertificateInline]

    date_hierarchy = "birthdate"

    list_filter = ("group",)

    @admin.display(description="ФИО")
    def display_credentials(self, obj: models.Child):
        return f"{obj.last_name} {obj.first_name} {obj.patronymic if obj.patronymic else '-'}"

    @admin.display(description="Пользователь")
    def display_user(self, obj: models.Child):
        if obj.user is None:
            return "-"
        return format_html(
            '<a href="{}">{} {} {}</a>',
            get_model_change(obj.user),
            obj.user.last_name,
            obj.user.first_name,
            obj.user.patronymic if obj.user.patronymic else "-",
        )

    display_user.allow_tags = True

    @admin.display(description="Группа")
    def display_group(self, obj: models.Child):
        return f"{obj.group.name if obj.group is not None else '-'}"
