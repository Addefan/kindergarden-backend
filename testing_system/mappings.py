from django import forms
from django.db.models import QuerySet

from testing_system.enums import QuestionType


class QuestionFieldFactory:
    @staticmethod
    def get_field_class(question_type, queryset: QuerySet) -> forms.Field:
        if question_type not in QuestionType:
            raise ValueError("Incorrect question type!")

        field_mapping = {QuestionType.SELECT: forms.ModelChoiceField,
                         QuestionType.MULTISELECT: forms.ModelMultipleChoiceField, }
        widget_mapping = {QuestionType.SELECT: forms.RadioSelect,
                          QuestionType.MULTISELECT: forms.CheckboxSelectMultiple, }

        return field_mapping[question_type](
            queryset=queryset, widget=widget_mapping[question_type]
        )
