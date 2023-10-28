from django import forms
from django.db.models import QuerySet
from django.utils.translation import gettext_lazy as _

from testing_system.enums import QuestionType, Months

# dict to generalize all month numbers into three categories: May, September and December
months_generalization = {
    Months.DECEMBER: [Months.DECEMBER, Months.JANUARY, Months.FEBRUARY, Months.MARCH],
    Months.MAY: [Months.APRIL, Months.MAY, Months.JUNE, Months.JULY],
    Months.SEPTEMBER: [Months.AUGUST, Months.SEPTEMBER, Months.OCTOBER, Months.NOVEMBER],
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
