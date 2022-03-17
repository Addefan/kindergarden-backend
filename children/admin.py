from django.contrib import admin
from django.utils.html import format_html
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from import_export.fields import Field

from children import models
from core.utils.admin_utils import get_model_change


class ChildResource(resources.ModelResource):
    parent_first_name = Field()
    parent_last_name = Field()
    parent_patronymic = Field()

    class Meta:
        model = models.Child
        fields = (
            'id',
            'first_name',
            'last_name',
            'patronymic',
            'birthdate',
            'address_official',
            'address_real',
            'group__name',
            'user__email',
            'parent_phone',
        )
        import_id_fields = (
            'first_name',
            'last_name',
            'patronymic',
            # 'parent_first_name',
            # 'parent_last_name',
            # 'parent_patronymic',
        )

    def dehydrate_parent_first_name(self, child: models.Child):
        try:
            return child.user.parent_set.first().first_name
        except Exception:
            return ""

    def dehydrate_parent_last_name(self, child: models.Child):
        try:
            return child.user.parent_set.first().last_name
        except Exception:
            return ""

    def dehydrate_parent_patronymic(self, child: models.Child):
        try:
            return child.user.parent_set.first().patronymic
        except Exception:
            return ""

    def dehydrate_parent_phone(self, child: models.Child):
        try:
            return child.user.parent_set.first().phone
        except Exception:
            return ""

    def get_export_headers(self):
        default_headers = super(ChildResource, self).get_export_headers()
        headers_map = {header: self._meta.model._meta.get_field(header).verbose_name
                       for header in default_headers if not ('__' in header or header.startswith('parent'))}
        headers_map.update({
            'parent_first_name': 'Имя родителя',
            'parent_last_name': 'Фамилия родителя',
            'parent_patronymic': 'Отчество родителя',
            'parent_phone': "Телефон родителя",
            'user__email': "Почта родителя",
            'group__name': "Название группы",
        })
        return list(map(lambda s: headers_map.get(s, s), default_headers))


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
class ChildAdmin(ImportExportModelAdmin):
    resource_class = ChildResource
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
