from itertools import chain

from django import forms
from django.forms import inlineformset_factory, BaseFormSet, BaseModelFormSet
from slugify import slugify

from testing_system.enums import QuestionType
from testing_system.models import Test, Session, Answer, Variant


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
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget = forms.HiddenInput()

    class Meta:
        model = Session
        fields = ("test", "started_at", "child",)


class AnswerForm(forms.ModelForm):
    def __init__(self, answer_variants, question_type, question_name, *args, **kwargs):
        super().__init__(*args, **kwargs)
        match question_type:
            case QuestionType.SELECT:
                self.fields["variant"] = forms.ModelChoiceField(
                    queryset=Variant.objects.filter(pk__in=answer_variants),
                    widget=forms.RadioSelect)
            case QuestionType.MULTISELECT:
                self.fields["variant"] = forms.ModelMultipleChoiceField(
                    queryset=Variant.objects.filter(pk__in=answer_variants), widget=forms.CheckboxSelectMultiple)
        self.fields["variant"].label = question_name

    def clean(self):
        super().clean()
        # making 'variant' field iterable so that many-to-many relation's saving works properly
        variant = self.cleaned_data["variant"]
        self.cleaned_data["variant"] = [variant] if isinstance(variant, Variant) else variant

    class Meta:
        model = Answer
        fields = ("variant",)


class BaseAnswerFormSet(BaseModelFormSet):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for form in self.forms:
            form.empty_permitted = False

    def get_form_kwargs(self, index):
        kwargs = super().get_form_kwargs(index)
        question = kwargs["questions"][index]
        return {
            "answer_variants": question["variants"],
            "question_type": question["type"],
            "question_name": question["name"]
        }
