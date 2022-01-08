from django_filters import rest_framework as filters

from kindergarten.models import IndividualVisit, GroupVisit, VbmappFirstLevel, VbmappSecondLevel, VbmappThirdLevel


class IndividualVisitFilterSet(filters.FilterSet):
    class Meta:
        model = IndividualVisit
        fields = {
            'id': ['exact'],
            'course': ['exact'],
            'child': ['exact'],
            'date': ['exact', 'year__exact', 'month__exact', ],
            'status': ['exact'],
        }


class GroupVisitFilterSet(filters.FilterSet):
    class Meta:
        model = GroupVisit
        fields = {
            'id': ['exact'],
            'child': ['exact'],
            'date': ['exact', 'year__exact', 'month__exact', ],
            'status': ['exact'],
        }


class VbmappFirstLevelFilterSet(filters.FilterSet):
    class Meta:
        model = VbmappFirstLevel
        fields = {
            'id': ['exact'],
            'vbmapp__child': ['exact'],
        }


class VbmappSecondLevelFilterSet(filters.FilterSet):
    class Meta:
        model = VbmappSecondLevel
        fields = {
            'id': ['exact'],
            'vbmapp__child': ['exact'],
        }


class VbmappThirdLevelFilterSet(filters.FilterSet):
    class Meta:
        model = VbmappThirdLevel
        fields = {
            'id': ['exact'],
            'vbmapp__child': ['exact'],
        }


