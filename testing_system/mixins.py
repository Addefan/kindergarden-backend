import re
from typing import Iterable, Optional

from django.conf import settings
from django.db.models import Model, QuerySet
from django.forms import Field
from django_filters.filterset import BaseFilterSet


class DynamicFieldsMixin:
    # override these attributes
    fields: Iterable[str] = []
    model: Model = Model

    def parse_field_string(self, fields_sequence: str) -> Field:
        """
        Parses string to get fields:
        'child.group' -> <django.db.models.fields.related.ForeignKey: group>
        """
        fields_list: list[str] = fields_sequence.split(".")
        model = self.model

        for i in range(len(fields_list) - 1):
            model = getattr(getattr(getattr(model, fields_list[i]), "field"), "related_model")

        return getattr(model, fields_list[-1]).field

    def get_fields_from_model(self) -> list[Field]:
        """
        Extracts model's fields using `fields` iterable object:
        'name' -> Test.name.field,
        'author' -> Test.author.field,
        ...
        """
        return list(map(self.parse_field_string, self.fields))

    def get_fields_context_data(self) -> dict[str, list[Field]]:
        return {
            "fields": self.get_fields_from_model(),
        }


class PaginationMixin:
    paginate_by = settings.DEFAULT_PAGE_SIZE

    def get_query_params(self) -> dict[str, dict]:
        return {
            "query_params": dict(self.request.GET)
        }


class BaseFilterMixin:
    filter_set_class: BaseFilterSet = BaseFilterSet

    def get_filter_backend(self):
        qs: QuerySet = super().get_queryset()
        return self.filter_set_class(self.request.GET, qs)

    def get_queryset(self):
        return self.get_filter_backend().qs

    def get_context_data(self, *, object_list=None, **kwargs):
        return {
            **super().get_context_data(object_list=object_list, **kwargs),
            "form": self.get_filter_backend().form
        }


class OrderingMixin:
    default_ordering_field: str = "id"

    def get_ordering(self) -> str:
        ordering = ("" if self.request.GET.get("type", "asc") == "asc" else "-") \
                   + self.request.GET.get("ordering", self.default_ordering_field)

        if parsed_ordering_string := re.match(r"(?P<desc>-*)group", ordering):
            ordering = parsed_ordering_string.groupdict().get("desc") + "child__group__name"

        return ordering

    def get_ordering_query_params(self) -> dict[str, str]:
        return {
            "ordering": self.request.GET.get("ordering", ""),
            "type": self.request.GET.get("type", "asc"),
        }


class BaseFilterOrderingMixin(BaseFilterMixin, OrderingMixin):
    def get_context_data(self, *, object_list=None, **kwargs):
        return super(BaseFilterOrderingMixin, self).get_context_data(object_list=object_list,
                                                                     **kwargs) | self.get_ordering_query_params()


class BaseSelectMixin:
    field_name = None
    actor = None

    def get_initial(self):
        initial = {"test": self.request.GET.get("test")}
        instance = self.request.GET.get(self.field_name)

        if instance:
            initial[self.field_name] = instance

        return initial

    def get_form_kwargs(self):
        return super().get_form_kwargs() | {"queryset": self.get_queryset(),
                                                                 "field_name": self.field_name}

    def get_context_data(self, *, object_list=None, **kwargs):
        return super().get_context_data(object_list=object_list, **kwargs) | {
            "actor": self.actor
        }


class SelectGroupMixin(BaseSelectMixin):
    field_name = "group"
    actor = "группы"


class SelectChildMixin(BaseSelectMixin):
    field_name = "child"
    actor = "ребенка"

    def get_context_data(self, *, object_list=None, **kwargs):
        return super(SelectChildMixin, self).get_context_data(object_list=object_list, **kwargs) | {
            "test": self.request.GET.get("test"),
            "group": self.request.GET.get("group"),
        }