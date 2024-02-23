from django.contrib import admin
from django.template.defaultfilters import truncatechars
from django.utils.html import format_html

from testing_system.enums import YandexFormResultStatus, YandexFormResultAnswerFields
from testing_system.models import YandexFormResult
from testing_system.tasks import send_accepted_application_notifications


class AdminActionsMixin:
    def get_actions(self, request):
        actions = super().get_actions(request)
        actions.pop("delete_selected", False)

        return actions


class AdminDisplayMixin:
    def get_list_display(self, request):
        list_display = ["credentials", "name", "nomination", "competition_work", "annotations", "status"]

        return tuple(list_display)

    @staticmethod
    def get_answers_field_value(obj, field):
        return obj.answers.get(field)

    @admin.display(description="ФИО")
    def credentials(self, obj):
        return self.get_answers_field_value(obj, getattr(YandexFormResultAnswerFields, self.credentials.__name__).value)

    @admin.display(description="Название работы")
    def name(self, obj):
        return self.get_answers_field_value(obj, getattr(YandexFormResultAnswerFields, self.name.__name__).value)

    @admin.display(description="Номинация")
    def nomination(self, obj):
        return self.get_answers_field_value(obj, getattr(YandexFormResultAnswerFields, self.nomination.__name__).value)

    @admin.display(description="Конкурсная работа")
    def competition_work(self, obj):
        link = self.get_answers_field_value(
            obj, getattr(YandexFormResultAnswerFields, self.competition_work.__name__).value
        )
        return format_html("<a href='%s' target=_blank>%s</a>" % (link, truncatechars(link, 25)))

    @admin.display(description="Аннотации")
    def annotations(self, obj):
        link = self.get_answers_field_value(obj, getattr(YandexFormResultAnswerFields, self.annotations.__name__).value)
        return format_html("<a href='%s' target=_blank>%s</a>" % (link, truncatechars(link, 25)))


@admin.register(YandexFormResult)
class YandexFormResultAdmin(AdminActionsMixin, AdminDisplayMixin, admin.ModelAdmin):
    actions = ["accept_marked_applications", "decline_marked_applications"]
    list_display_links = None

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
