import datetime

from django.db.models import QuerySet
from django.forms import BaseFormSet

from testing_system.models import Session, Answer


def get_current_datetime():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def create_questions_dict(qs: QuerySet) -> list:
    result = []
    for question in qs:
        result.append({
            "name": question.name,
            "type": question.type,
            "variants": question.variants.values_list("id", flat=True),
        })

    return result


def prepare_and_create_session(session: Session, formset: BaseFormSet) -> None:
    """A function for preparing results from formset answers"""
    session.score_count = 0
    session.interpretation_text = ""
    session.ind_edu_program_text = ""

    session.ended_at = get_current_datetime()
    session.save()


def bulk_create_answers(session: Session, formset: BaseFormSet) -> None:
    answers = []
    answer_variants = []
    for form in formset.forms:
        form.instance.session = session
        form.instance.test = session.test
        answers.append(form.instance)
        for variant in form.cleaned_data["variants"]:
            answer_variants.append(
                Answer.variants.through(answer=form.instance, variant=variant, variant_text=variant.text)
            )

    Answer.objects.bulk_create(answers)
    Answer.variants.through.objects.bulk_create(answer_variants)
