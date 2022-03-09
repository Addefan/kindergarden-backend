from django.contrib import admin
from django.utils.html import format_html

from children import models
from core.utils.admin_utils import get_model_change


@admin.register(
    models.Anamnesis,
    models.Application,
    models.MedicalData,
    models.BirthCertificate,
)
class ChildrenAdmin(admin.ModelAdmin):
    pass


@admin.register(models.Child)
class ChildAdmin(admin.ModelAdmin):
    list_display = ('display_credentials', 'display_user', 'display_group', 'birthdate')
    search_fields = (
    'first_name', 'last_name', 'patronymic', 'user__first_name', 'user__last_name', 'user__patronymic', 'group__name',
    'birthdate')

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
