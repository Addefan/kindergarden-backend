from django.contrib import admin

from testing_system.enums import YandexFormResultStatus
from testing_system.models import YandexFormResult
from testing_system.tasks import send_accepted_application_notifications


# Register your models here.
@admin.register(YandexFormResult)
class YandexFormResultAdmin(admin.ModelAdmin):
    readonly_fields = ("answers", "author")
    list_display = ("author", "answers", "status")
    actions = ["accept_marked_applications", "decline_marked_applications"]

    @staticmethod
    def handle_marked_applications(queryset, status):
        queryset.update(status=status)

    @admin.action(description="Принять выбранные заявки")
    def accept_marked_applications(self, request, queryset):
        recipients = list(
            queryset.fetch_json_field_values("email", "Адрес электронной почты").values_list("email", flat=True)
        )
        send_accepted_application_notifications.delay(recipients)
        return self.handle_marked_applications(queryset, YandexFormResultStatus.accepted)

    @admin.action(description="Отклонить выбранные заявки")
    def decline_marked_applications(self, request, queryset):
        return self.handle_marked_applications(queryset, YandexFormResultStatus.declined)
