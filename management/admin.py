from datetime import datetime

from django.contrib import admin, messages
from django.urls import path
from django.shortcuts import redirect

from .models import Holiday


class HolidayAdmin(admin.ModelAdmin):
    list_display = ("date", "description")
    ordering = ("-date",)
    change_list_template = "change_list.html"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path("create_holidays/", self.admin_site.admin_view(self.create_holidays_view), name="create_holidays"),
        ]
        return custom_urls + urls

    def create_holidays_view(self, request):
        current_year = datetime.now().year

        existing_holidays = Holiday.objects.filter(date__year=current_year)

        if existing_holidays.exists():
            messages.warning(request, f"Выходные для {current_year} года уже существуют.")
        else:
            Holiday.auto_parse_holidays()
            messages.success(request, f"Выходные для {current_year} года успешно созданы.")

        return redirect("admin:management_holiday_changelist")


admin.site.register(Holiday, HolidayAdmin)
