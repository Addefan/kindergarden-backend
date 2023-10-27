import coreapi
from rest_framework import filters


class AppointmentsSpecialistFilter(filters.BaseFilterBackend):
    def filter_queryset(self, request, queryset, view):
        specialist = request.query_params.get("specialist", None)
        kwargs = {"specialist_id": specialist}
        if specialist:
            queryset = queryset.filter(**kwargs)

        return queryset

    def get_schema_fields(self, view):
        fields = [coreapi.Field(name="specialist", description="Specialist ID", required=False, location="query")]
        return fields
