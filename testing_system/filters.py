import django_filters

from testing_system.models import Test


class TestFilterSet(django_filters.FilterSet):
    created_at = django_filters.DateTimeFromToRangeFilter(field_name="created_at",
                                                          label=Test.created_at.field.verbose_name)
    updated_at = django_filters.DateTimeFromToRangeFilter(field_name="updated_at",
                                                          label=Test.updated_at.field.verbose_name)
    name = django_filters.CharFilter(field_name="name", lookup_expr="icontains",
                                     label=Test.name.field.verbose_name)


    class Meta:
        model = Test
        fields = ("created_at", "updated_at", "name")
