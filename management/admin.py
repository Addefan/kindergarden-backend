from django.contrib import admin
from django.http import HttpResponseBadRequest

from management.models import Holiday


@admin.register(Holiday)
class HolidayAdmin(admin.ModelAdmin):
    list_display = ('type', 'date', 'group', 'course', 'description')
    ordering = ('-date', )
    pass
