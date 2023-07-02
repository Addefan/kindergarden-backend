from typing import Iterable

from django.db.models import Model, QuerySet
from django.forms import Field
from django_filters.filterset import BaseFilterSet


class LookupGenerator:
    def __init__(self, lookup_expr: str) -> None:
        self.lookup_expr = lookup_expr

    def generate_lookup(self, attribute: str) -> str:
        return "__".join((attribute, self.lookup_expr))


class DynamicFieldsMixin:
    # override these attributes
    fields: Iterable[Field] = []
    model: Model = Model

    def get_fields_from_model(self):
        """
        Extracts model's fields using `fields` iterable object:
        'name' -> Test.name.field,
        'author' -> Test.author.field,
        ...
        """
        return list(map(lambda x: getattr(self.model, x).field, self.fields))


class BaseFilterMixin:
    filter_set_class: BaseFilterSet = BaseFilterSet

    def get_filter_backend(self):
        qs: QuerySet = super().get_queryset()
        return self.filter_set_class(self.request.GET, qs)

    def get_queryset(self):
        return self.get_filter_backend().qs

    def get_context_data(self, *, object_list=None, **kwargs):
        return {**super().get_context_data(object_list=object_list,
                                           **kwargs),
                "form": self.get_filter_backend().form
                }
