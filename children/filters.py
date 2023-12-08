from rest_framework import filters

from staff.services import check_specialist


class IsSpecialistChildFilter(filters.BaseFilterBackend):
    def filter_queryset(self, request, queryset, view):
        specialist = check_specialist(request.user)
        if specialist:
            return queryset.filter(group__in=specialist.group_set.all())
        return queryset
