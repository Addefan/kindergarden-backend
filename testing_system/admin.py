from django.contrib import admin

from testing_system.enums import YandexFormResultStatus
from testing_system.models import YandexFormResult
from testing_system.tasks import send_accepted_application_notifications


class AdminActionsMixin:
    def get_actions(self, request):
        actions = super().get_actions(request)
        actions.pop("delete_selected", False)

        return actions


@admin.register(YandexFormResult)
class YandexFormResultAdmin(AdminActionsMixin, admin.ModelAdmin):
    readonly_fields = ("answers", "author")
    list_display = ("author", "answers", "status")
    actions = ["accept_marked_applications", "decline_marked_applications"]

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
