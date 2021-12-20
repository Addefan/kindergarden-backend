from django.contrib import admin

from staff import models


@admin.register(models.Specialist, models.Supervisor)
class StaffAdmin(admin.ModelAdmin):
    pass
