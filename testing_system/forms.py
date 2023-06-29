from django import forms

from testing_system.models import Test


class TestForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["slug"].required = False

    def save(self, *args, **kwargs):
        self.instance.author = self.initial["author"]
        return super(TestForm, self).save(*args, **kwargs)

    class Meta:
        labels = ""
        model = Test
        fields = ("name", "description", "slug",)
