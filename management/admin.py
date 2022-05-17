from django.contrib import admin
from django.http import HttpResponseBadRequest

from management.models import Holiday


@admin.register(Holiday)
class HolidayAdmin(admin.ModelAdmin):
    list_display = ('date', 'description')
    ordering = ('-date', )
    pass
