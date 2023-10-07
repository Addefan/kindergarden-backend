from django_filters import ModelMultipleChoiceFilter
from django_filters.fields import ModelMultipleChoiceField, ModelChoiceField


class GroupMultipleChoiceField(ModelMultipleChoiceField):
    def label_from_instance(self, obj):
        """
        Convert objects into strings and generate the labels for the choices
        presented by this object. Subclasses can override this method to
        customize the display of the choices.
        """
        return obj.name


class GroupMultipleChoiceFilter(ModelMultipleChoiceFilter):
    field_class = GroupMultipleChoiceField
