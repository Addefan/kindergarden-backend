from django import forms
from django.core.validators import FileExtensionValidator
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


class FileForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["json_file"].widget.attrs["class"] = "form-control my-3"
        self.fields["json_file"].label = "Загрузите тест в формате json"

    json_file = forms.FileField(validators=[FileExtensionValidator(allowed_extensions=["json"])])
