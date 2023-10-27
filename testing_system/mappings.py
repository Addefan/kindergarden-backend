from django import forms
from django.db.models import QuerySet
from django.utils.translation import gettext_lazy as _

from testing_system.enums import QuestionType


# dict to generalize all month numbers into three categories: May, September and December
months_generalization = {
    1: 12,
    2: 12,
    3: 12,
    12: 12,  # January, February, March, December -> December
    4: 5,
    5: 5,
    6: 5,
    7: 5,  # April, May, June, July -> May
    8: 9,
    9: 9,
    10: 9,
    11: 9,  # August, September, October, November -> September
}


class QuestionFieldFactory:
    @staticmethod
    def get_field_class(question_type, queryset: QuerySet) -> forms.Field:
        if question_type not in QuestionType:
            raise ValueError("Incorrect question type!")

        field_mapping = {
            QuestionType.SELECT: forms.ModelChoiceField,
            QuestionType.MULTISELECT: forms.ModelMultipleChoiceField,
        }
        widget_mapping = {
            QuestionType.SELECT: forms.RadioSelect,
            QuestionType.MULTISELECT: forms.CheckboxSelectMultiple,
        }

        return field_mapping[question_type](
            error_messages={"required": _("Выберите вариант ответа")},
            queryset=queryset,
            widget=widget_mapping[question_type],
        )
