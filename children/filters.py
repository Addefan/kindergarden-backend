from rest_framework import filters

from staff.models import Specialist
from users.enums import BaseUserRole


class IsSpecialistChildFilter(filters.BaseFilterBackend):
    def filter_queryset(self, request, queryset, view):
        if request.user.role == BaseUserRole.SPECIALIST:
            specialist = Specialist.objects.get(user=request.user)
            return queryset.filter(group__in=specialist.group_set.all())
        return queryset
