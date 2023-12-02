from django.contrib import admin

from consultations.models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    def has_change_permission(self, request, obj=None):
        return False
