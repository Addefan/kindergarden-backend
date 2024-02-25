from enum import Enum
from functools import partial

from django.contrib import admin
from django.template.defaultfilters import truncatechars
from django.template.loader import render_to_string
from django.utils.html import format_html

from testing_system.enums import YandexFormResultStatus, YandexFormResultAnswerFields, NominationChoices
from testing_system.models import YandexFormResult
from testing_system.tasks import send_accepted_application_notifications


class AdminActionsMixin:
    def get_actions(self, request):
        actions = super().get_actions(request)
        actions.pop("delete_selected", False)

        return actions


class BaseJSONFieldAdminDisplayMixin:
    answer_fields_class: Enum = None

    @staticmethod
    def get_answers_field_value(obj, field):
        return obj.answers.get(field)

    def base_json_admin_field(self, obj, name):
        return self.get_answers_field_value(obj, getattr(self.answer_fields_class, name).value)

    def base_json_admin_field_as_link(self, obj, name):
        link = self.get_answers_field_value(obj, getattr(self.answer_fields_class, name).value)
        return render_to_string("testing_system/snippets/admin/links.html", {"link": link, "title": link})


class YandexFormResultAdminDisplayMixin(BaseJSONFieldAdminDisplayMixin):
    answer_fields_class = YandexFormResultAnswerFields
    list_display = ["credentials", "name", "nomination", "competition_work", "annotations", "status"]

    @admin.display(description="ФИО")
    def credentials(self, obj):
        return self.base_json_admin_field(obj, self.credentials.__name__)

    @admin.display(description="Название работы")
    def name(self, obj):
        return self.base_json_admin_field(obj, self.name.__name__)

    @admin.display(description="Номинация")
    def nomination(self, obj):
        return self.base_json_admin_field(obj, self.nomination.__name__)

    @admin.display(description="Конкурсная работа")
    def competition_work(self, obj):
        return self.base_json_admin_field_as_link(obj, self.competition_work.__name__)

    @admin.display(description="Аннотации")
    def annotations(self, obj):
        return self.base_json_admin_field_as_link(obj, self.annotations.__name__)


class YandexFormResultChoicesFilter(admin.SimpleListFilter):
    title = "Фильтрация по номинации"
    parameter_name = "nomination"
    choices_class = NominationChoices

    def get_filter_lookup(self):
        return "__".join(["answers", getattr(YandexFormResultAnswerFields, self.parameter_name).value])

    def lookups(self, request, model_admin):
        return self.choices_class.choices

    def queryset(self, request, queryset):
        filter_lookups = {}
        if self.value() in self.choices_class.values:
            value = self.choices_class.labels[int(self.value()) - 1]
            filter_lookups[self.get_filter_lookup()] = value

        return queryset.filter(**filter_lookups)


@admin.register(YandexFormResult)
class YandexFormResultAdmin(AdminActionsMixin, YandexFormResultAdminDisplayMixin, admin.ModelAdmin):
    actions = ["accept_marked_applications", "decline_marked_applications"]
    list_display_links = None
    list_filter = (YandexFormResultChoicesFilter,)

    @staticmethod
    def handle_marked_applications(queryset, status):
        queryset.update(status=status)

    @admin.action(description=f"Принять выбранные {YandexFormResult._meta.verbose_name_plural.lower()}")
    def accept_marked_applications(self, request, queryset):
        recipients = list(
            queryset.fetch_json_field_values("email", "Адрес электронной почты")
            .exclude(status=YandexFormResultStatus.accepted)
            .values_list("email", flat=True)
        )
        send_accepted_application_notifications.delay(recipients)
        return self.handle_marked_applications(queryset, YandexFormResultStatus.accepted)

    @admin.action(description=f"Отклонить выбранные {YandexFormResult._meta.verbose_name_plural.lower()}")
    def decline_marked_applications(self, request, queryset):
        return self.handle_marked_applications(queryset, YandexFormResultStatus.declined)
