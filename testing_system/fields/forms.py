from django.forms import ModelChoiceField


class SelectChildChoiceField(ModelChoiceField):
    def label_from_instance(self, obj):
        return obj.full_name
