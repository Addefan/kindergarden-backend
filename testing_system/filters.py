import re

import coreapi
import django_filters
from django import forms
from django.db.models import Q, QuerySet
from rest_framework.filters import BaseFilterBackend

from testing_system.models import Test, Session
from testing_system.querysets import SessionQuerySet
from testing_system.services.db import select_related
from testing_system.services.lookups import LookupGenerator
from testing_system.services.regex import clean_value


class TestFilterSet(django_filters.FilterSet):
    search = django_filters.CharFilter(method='filter_search', label="",
                                       widget=forms.TextInput(attrs={"class": "form-control",
                                                                     "placeholder": "Поиск..."}))
    created_at = django_filters.DateTimeFromToRangeFilter(field_name="created_at",
                                                          label=Test.created_at.field.verbose_name,
                                                          widget=forms.SplitDateTimeWidget(
                                                              attrs={"type": "datetime-local",
                                                                     "class": "form-control"}
                                                          ))
    updated_at = django_filters.DateTimeFromToRangeFilter(field_name="updated_at",
                                                          label=Test.updated_at.field.verbose_name,
                                                          widget=forms.SplitDateTimeWidget(
                                                              attrs={"type": "datetime-local",
                                                                     "class": "form-control"}
                                                          ))
    name = django_filters.CharFilter(field_name="name", lookup_expr="icontains",
                                     label=Test.name.field.verbose_name,
                                     widget=forms.TextInput(attrs={"class": "form-control"}))

    def filter_search(self, queryset, name, value):
        lookup_expr = "icontains"
        lookup_generator: LookupGenerator = LookupGenerator(lookup_expr)
        name_lookup = lookup_generator.generate_lookup("name")
        description_lookup = lookup_generator.generate_lookup("description")

        return queryset.filter(Q(**{name_lookup: value}) | Q(**{description_lookup: value}))

    @select_related("author")
    def filter_queryset(self, queryset: QuerySet) -> QuerySet:
        return super(TestFilterSet, self).filter_queryset(queryset)

    class Meta:
        model = Test
        fields = ("search", "created_at", "updated_at", "name",)


class SessionFilterSet(django_filters.FilterSet):
    child = django_filters.CharFilter(label="ФИО ребенка", method="filter_children",
                                      widget=forms.TextInput(attrs={"class": "form-control"}))
    started_at = django_filters.DateTimeFromToRangeFilter(field_name="started_at",
                                                          label=Session.started_at.field.verbose_name,
                                                          widget=forms.SplitDateTimeWidget(attrs={
                                                              "type": "datetime-local",
                                                              "class": "form-control"
                                                          }))

    def filter_children(self, queryset: SessionQuerySet, name, value):
        cleaned_value: str = clean_value(value)

        lookup_expr = "icontains"
        lookup_generator = LookupGenerator(lookup_expr)
        credentials_lookup = lookup_generator.generate_lookup("credentials")

        return queryset.add_credentials().filter(Q(**{credentials_lookup: cleaned_value}))

    @select_related("child")
    def filter_queryset(self, queryset: QuerySet) -> QuerySet:
        return super(SessionFilterSet, self).filter_queryset(queryset)
    
    class Meta:
        model = Session
        fields = ["started_at", "child"]


class TestChildFilter(BaseFilterBackend):
    def get_schema_fields(self, view):
        fields = [
            coreapi.Field(name="child_id", description="Child ID for tests getting", required=True, location="query")
        ]
        return fields


class AuthTokenCheckFilter(BaseFilterBackend):
    def get_schema_fields(self, view):
        fields = [
            coreapi.Field(name="token", description="Token from DRF", required=True, location="query")
        ]
        return fields
