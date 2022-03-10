import object_tools
from django.contrib.admin import site
from django.shortcuts import redirect
from django.urls import reverse

from core.utils.admin_utils import get_model_changelist
from management.admin import HolidayAdmin
from management.models import Holiday


class CreateHolidays(object_tools.ObjectTool):
    name = 'create'
    label = 'Сгенерировать выходные'


    def view(self, request, extra_context=None):
        Holiday.auto_parse_holidays()
        return redirect(get_model_changelist(self.model))


object_tools.tools.register(CreateHolidays, Holiday)
