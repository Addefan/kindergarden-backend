from django.contrib import admin
from django.urls import path
from django.shortcuts import redirect

from .models import Holiday

class HolidayAdmin(admin.ModelAdmin):
    list_display = ("date", "description")
    ordering = ("-date",)
    change_list_template = 'change_list.html'  # Путь к шаблону change_list.html внутри приложения

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('create_holidays/', self.admin_site.admin_view(self.create_holidays_view), name='create_holidays'),
        ]
        return custom_urls + urls

    def create_holidays_view(self, request):
        Holiday.auto_parse_holidays()
        self.message_user(request, "Выходные успешно созданы.")
        return redirect("admin:management_holiday_changelist")

admin.site.register(Holiday, HolidayAdmin)