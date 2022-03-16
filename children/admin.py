from django.contrib import admin
from django.utils.html import format_html

from children import models
from core.utils.admin_utils import get_model_change


@admin.register(models.Application)
class ApplicationAdmin(admin.ModelAdmin):  # TODO: override admin change status to approved confirms all parents
    list_display = ('child', 'colored_status', 'start_study_at', 'additional')
    fields = ('child', 'is_special_environ', 'is_adapted_study', 'start_study_at')

    @admin.display(description='Дополнительная информация')
    def additional(self, obj: models.Application):
        needs = [obj._meta.get_field(i).verbose_name for i in ['is_special_environ', 'is_adapted_study'] if
                 getattr(obj, i)]
        return format_html(f"<p>{'</br>'.join(needs)}</p>")

    @admin.display(description='Дополнительная информация')
    def colored_status(self, obj: models.Application):
        colors = {
            'on_approval': 'None',
            'approved': 'green',
            'declined': 'red',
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
class ChildAdmin(admin.ModelAdmin):
    list_display = ('display_credentials', 'display_user', 'display_group', 'birthdate')
    search_fields = (
        'first_name', 'last_name', 'patronymic', 'user__first_name', 'user__last_name', 'user__patronymic',
        'group__name',
        'birthdate')

    inlines = [AnamnesisInline, MedicalDataInline, BirthCertificateInline]

    date_hierarchy = 'birthdate'

    list_filter = ('group',)

    @admin.display(description='ФИО')
    def display_credentials(self, obj: models.Child):
        return f"{obj.last_name} {obj.first_name} {obj.patronymic if obj.patronymic else '-'}"

    @admin.display(description='Пользователь')
    def display_user(self, obj: models.Child):
        if obj.user is None:
            return '-'
        return format_html('<a href="{}">{} {} {}</a>', get_model_change(obj.user), obj.user.last_name,
                           obj.user.first_name, obj.user.patronymic if obj.user.patronymic else "-")

    display_user.allow_tags = True

    @admin.display(description='Группа')
    def display_group(self, obj: models.Child):
        return f"{obj.group.name if obj.group is not None else '-'}"
