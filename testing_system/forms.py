from django import forms
from django.forms import inlineformset_factory
from slugify import slugify

from testing_system.enums import QuestionType
from testing_system.models import Test, Session, Answer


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


class SessionForm(forms.ModelForm):
    class Meta:
        model = Session
        fields = ()


class AnswerForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        answer_choices = [(variant.id, variant.text) for variant in self.initial["variants"]]
        match self.initial["type"]:
            case QuestionType.SELECT:
                self.fields["variant"].widget = forms.RadioSelect(choices=answer_choices)
            case QuestionType.MULTISELECT:
                self.fields["variant"].widget = forms.CheckboxSelectMultiple(choices=answer_choices)
        self.fields["variant"].label = self.initial["question"]

    class Meta:
        model = Answer
        fields = ("variant",)


AnswerFormSet = inlineformset_factory(Session, Answer, form=AnswerForm, fields=("variant",), extra=5, max_num=100)
