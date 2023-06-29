from django import forms
from slugify import slugify

from testing_system.models import Test


class TestForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["slug"].required = False

    def save(self, *args, **kwargs):
        self.instance.author = self.initial["author"]
        if self.cleaned_data.get("slug") is None:
            self.instance.slug = slugify(self.cleaned_data.get("name"))

        return super(TestForm, self).save(*args, **kwargs)

    class Meta:
        labels = ""
        model = Test
        fields = ("name", "description", "slug",)
