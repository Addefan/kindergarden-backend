import coreapi
from django_filters import FilterSet, rest_framework, NumberFilter


class AppointmentsSpecialistFilterSet(FilterSet):
    specialist = NumberFilter(field_name="specialist")

    class Meta:
        fields = ["specialist"]


class AppointmentsSpecialistFilterBackend(rest_framework.DjangoFilterBackend):
    def filter_queryset(self, request, queryset, view):
        specialist = request.query_params.get("specialist", None)
        kwargs = {"specialist_id": specialist}
        if specialist:
            queryset = queryset.filter(**kwargs)

        return queryset

    def get_schema_fields(self, view):
        return [coreapi.Field(name="specialist", description="Specialist ID", required=False, location="query")]
