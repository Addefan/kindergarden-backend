from django import forms
from slugify import slugify

from testing_system.models import Test


class TestForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.label_suffix = ""
        self.fields["slug"].required = False
        for attr, value in self.fields.items():
            self.fields[attr].widget.attrs.update({"class": "form-control", "placeholder": "placeholder"})

    def save(self, *args, **kwargs):
        self.instance.author = self.initial["author"]
        if self.cleaned_data.get("slug") is None:
            self.instance.slug = slugify(self.cleaned_data.get("name"))

        return super(TestForm, self).save(*args, **kwargs)

    class Meta:
        model = Test
        fields = ("name", "description", "slug",)
