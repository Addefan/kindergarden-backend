from django import forms
from django.core.validators import FileExtensionValidator
from django.forms import BaseFormSet
from slugify import slugify

from testing_system.fields import SelectChildChoiceField
from testing_system.mappings import QuestionFieldFactory
from testing_system.models import Test, Session, Answer, Variant


class TestForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.label_suffix = ""
        self.fields["slug"].required = False
        for attr, value in self.fields.items():
            if attr == "is_main":
                self.fields[attr].widget.attrs.update({"class": "form-check-input"})
            else:
                self.fields[attr].widget.attrs.update({"class": "form-control", "placeholder": "placeholder"})

    def save(self, *args, **kwargs):
        self.instance.author = self.initial["author"]
        if self.cleaned_data.get("slug") is None:
            self.instance.slug = slugify(self.cleaned_data.get("name"))

        return super(TestForm, self).save(*args, **kwargs)

    class Meta:
        model = Test
        fields = (
            "name",
            "description",
            "slug",
            "is_main",
        )


class SessionForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget = forms.HiddenInput()

    class Meta:
        model = Session
        fields = (
            "test",
            "started_at",
            "child",
        )


class AnswerForm(forms.ModelForm):
    def __init__(self, answer_variants, question_type, question_name, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["variants"] = QuestionFieldFactory.get_field_class(
            question_type=question_type, queryset=Variant.objects.filter(pk__in=answer_variants)
        )
        self.fields["variants"].label = question_name
        self.label_suffix = ""
        for attr, value in self.fields.items():
            self.fields[attr].widget.attrs.update({"class": "form-check-input"})

    def clean(self):
        super().clean()
        if self.errors:
            return self.cleaned_data
        # making 'variant' field iterable so that many-to-many relation's saving works properly
        variant = self.cleaned_data["variants"]
        self.cleaned_data["variants"] = [variant] if isinstance(variant, Variant) else variant
        return self.cleaned_data

    class Meta:
        model = Answer
        fields = ("variants",)


class BaseAnswerFormSet(BaseFormSet):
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
            "question_name": question["name"],
        }


class FileForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["json_file"].widget.attrs["class"] = "form-control my-3"
        self.fields["json_file"].label = "Загрузите тест в формате json"

    json_file = forms.FileField(validators=[FileExtensionValidator(allowed_extensions=["json"])])


class BaseSelectForm(forms.Form):
    field_class = forms.ModelChoiceField

    def __init__(self, *args, **kwargs):
        queryset = kwargs.pop("queryset")
        field_name = kwargs.pop("field_name")
        super().__init__(*args, **kwargs)
        self.fields[field_name] = self.field_class(
            queryset=queryset,
            widget=forms.Select(
                attrs={
                    "class": "mt-3 select-group selectpicker form-control",
                    "title": "Ничего не выбрано",
                }
            ),
            empty_label=None,
            label="",
        )
        self.fields["test"] = forms.UUIDField(widget=forms.HiddenInput())


class SelectGroupForm(BaseSelectForm):
    pass


class SelectChildForm(BaseSelectForm):
    field_class = SelectChildChoiceField
