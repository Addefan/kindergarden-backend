import coreapi
from django_filters import FilterSet, rest_framework, NumberFilter


class AppointmentsSpecialistFilterSet(FilterSet):
    specialist = NumberFilter(field_name="specialist")

    class Meta:
        fields = ["specialist"]


class AppointmentsSpecialistFilterBackend(rest_framework.DjangoFilterBackend):
    def get_schema_fields(self, view):
        return [coreapi.Field(name="specialist", description="Specialist ID", required=False, location="query")]
