import operator

import coreapi
import coreschema
import django_filters
from django import forms
from django.db.models import Q, QuerySet, Subquery
from django_filters import NumberFilter, utils
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import BaseFilterBackend

from kindergarten.models import Group
from testing_system.fields import GroupMultipleChoiceFilter
from testing_system.models import Test, Session
from testing_system.querysets import SessionQuerySet, QuestionQuerySet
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
                                                                     "class": "form-control mb-2"}
                                                          ))
    updated_at = django_filters.DateTimeFromToRangeFilter(field_name="updated_at",
                                                          label=Test.updated_at.field.verbose_name,
                                                          widget=forms.SplitDateTimeWidget(
                                                              attrs={"type": "datetime-local",
                                                                     "class": "form-control mb-2"}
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
    child = django_filters.CharFilter(label="ФИО ребенка", method="filter_by_children",
                                      widget=forms.TextInput(attrs={"class": "form-control"}))
    started_at = django_filters.DateTimeFromToRangeFilter(field_name="started_at",
                                                          label=Session.started_at.field.verbose_name,
                                                          widget=forms.SplitDateTimeWidget(attrs={
                                                              "type": "datetime-local",
                                                              "class": "form-control mb-2"
                                                          }))
    group = GroupMultipleChoiceFilter(field_name="child__group__name",
                                      label=Group._meta.verbose_name_plural,
                                      queryset=Group.objects.all(),
                                      method="filter_by_group",
                                      widget=forms.SelectMultiple(attrs={
                                          "class": "selectpicker form-control",
                                          "title": "Ничего не выбрано",
                                      }), null_value="", null_label="Без группы")

    def filter_by_group(self, queryset: SessionQuerySet, name, value):
        if not value:
            return queryset

        has_none: bool = "" in value
        if has_none:
            value.remove("")
        value = list(map(operator.attrgetter("name"), value))

        lookup_generator = LookupGenerator("in")
        lookup = lookup_generator.generate_lookup(name)
        filter_lookup = Q(**{lookup: value})
        if has_none:
            filter_lookup |= Q(**{LookupGenerator("isnull").generate_lookup("child__group"): True})
        return queryset.filter(filter_lookup)

    def filter_by_children(self, queryset: SessionQuerySet, name, value):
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
        fields = ["started_at", "child", "group"]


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


class SessionListAggregatedByChildFilter(django_filters.FilterSet):
    group = NumberFilter(field_name="group_id")
    child = NumberFilter(field_name="id")

    class Meta:
        fields = ["group", "child"]


class SessionFilterBackend(DjangoFilterBackend):
    def get_schema_fields(self, view):
        return [
            coreapi.Field(name="group", description="Kingergarten children group ID",
                          required=False, location="query",
                          schema=coreschema.Integer()),
            coreapi.Field(name="child", description="Child ID",
                          required=False, location="query",
                          schema=coreschema.Integer()),
            coreapi.Field(name="diagnostics", description="Diagnostics ID",
                          required=False, location="query",
                          schema=coreschema.Integer())
        ]

    def filter_queryset(self, request, queryset, view):
        if view.action == "retrieve":
            subquery: Subquery = Subquery(Session.objects.fetch_sessions_aggregated_by_time())
            filter_conditions: Q = Q(session__started_at__in=subquery)\
                                   & Q(session__test_id=int(view.kwargs[view.lookup_field]))
            queryset = queryset.filter(filter_conditions)

        return super(SessionFilterBackend, self).filter_queryset(request, queryset, view)


class RadarChartChildFilter(BaseFilterBackend):
    def get_schema_fields(self, view):
        fields = [
            coreapi.Field(name="child_id", description="Child ID for DB", required=True, location="query")
        ]
        return fields
