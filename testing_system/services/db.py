from typing import Union, Optional

from django.db.models import QuerySet
from django.forms import BaseFormSet

from testing_system.models import Session, Answer, InterpretationRanges
from testing_system.querysets import InterpretationRangesQuerySet
from testing_system.services.utils import get_current_datetime, put_period


def create_questions_dict(qs: QuerySet) -> list:
    result = []
    for question in qs:
        result.append(
            {
                "name": question.name,
                "type": question.type,
                "variants": question.variants.values_list("id", flat=True),
            }
        )

    return result


def prepare_and_create_session(session: Session, formset: BaseFormSet) -> None:
    """A function for preparing results from formset answers"""

    prepared_attributes = prepare_session_attributes(session, formset)

    session.score_count = prepared_attributes["score_count"]
    session.interpretation_text = prepared_attributes["interpretation_text"]
    session.ind_edu_program_text = prepared_attributes["ind_edu_program_text"]
    session.ended_at = get_current_datetime()
    session.save()

    Answer.objects.bulk_create(prepared_attributes["answers"])
    Answer.variants.through.objects.bulk_create(prepared_attributes["answer_variants"])


def prepare_session_attributes(session: Session, formset: BaseFormSet) -> dict:
    """A method to create lists for bulk creating answers and individual education program"""

    answers = []
    answer_variants = []
    ind_edu_program_text = ""
    interpretation_text = ""
    score_count = 0

    for form in formset.forms:
        form.instance.session = session
        form.instance.test = session.test
        answers.append(form.instance)
        for variant in form.cleaned_data["variants"]:
            ind_edu_program_text += put_period(variant, "ind_edu_program_text")
            interpretation_text += put_period(variant, "interpretation_text")
            score_count += variant.score
            answer_variants.append(
                Answer.variants.through(answer=form.instance, variant=variant, variant_text=variant.text)
            )

    return {
        "answers": answers,
        "answer_variants": answer_variants,
        "ind_edu_program_text": ind_edu_program_text,
        "score_count": score_count,
        "interpretation_text": interpretation_text,
    }


def set_interpretation_range_level(
    score: Union[int, float], queryset: InterpretationRangesQuerySet, title: Optional[str] = None
) -> int:
    level = 1
    for interpretation_level in queryset:
        condition = interpretation_level["score_from"] <= score <= interpretation_level["score_to"]
        if title:
            condition = condition and (title == interpretation_level["test__name"])

        if condition:
            level = interpretation_level["level"]
            break

    return level
