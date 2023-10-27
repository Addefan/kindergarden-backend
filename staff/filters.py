from django_filters import rest_framework as filters

from staff.models import Feedback


class FeedbackFilterSet(filters.FilterSet):
    class Meta:
        model = Feedback
        fields = {
            "id": ["exact"],
            "author": ["exact"],
            "child": ["exact"],
        }
