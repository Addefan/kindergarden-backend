from typing import Callable
import json
import datetime
from tempfile import NamedTemporaryFile
from docx import Document
from docx.shared import Pt

from django.db.models import QuerySet, Q
from django.forms import BaseFormSet

from testing_system.models import Test, Variant, Question, Session, Answer, InterpretationRanges

from django.http import FileResponse
from django.db.models import QuerySet

from testing_system.services.utils import get_current_datetime


def select_related(attribute: str) -> Callable:
    """
    Optimizes SQL queries using `select_related` QuerySet's method
    """
    def decorator(func: Callable) -> Callable:
        def wrapper(self, queryset: QuerySet) -> QuerySet:
            optimized_queryset: QuerySet = queryset.select_related(attribute)
            return func(self, optimized_queryset)
        return wrapper
    return decorator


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
    score_count = 0

    for form in formset.forms:
        form.instance.session = session
        form.instance.test = session.test
        answers.append(form.instance)
        for variant in form.cleaned_data["variants"]:
            ind_edu_program_text += variant.ind_edu_program_text + "." \
                if variant.ind_edu_program_text[-1] not in "!?." else ""
            score_count += variant.score
            answer_variants.append(
                Answer.variants.through(answer=form.instance, variant=variant, variant_text=variant.text)
            )

    interpretation_range = InterpretationRanges.objects.filter(
        Q(score_from__lte=score_count) & Q(score_to__gte=score_count)).first()

    return {
        "answers": answers,
        "answer_variants": answer_variants,
        "ind_edu_program_text": ind_edu_program_text,
        "score_count": score_count,
        "interpretation_text": interpretation_range.interpretation_text if interpretation_range else ""
    }


def download_json(data):
    json_string = json.dumps(data)
    with NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        file_path = tmp.name
        with open(file_path, 'w') as json_file:
            json_file.write(json_string)
    response = FileResponse(open(file_path, 'rb'), as_attachment=True)
    return response


def import_json(data, user):
    is_load = True
    try:
        test = Test.objects.create(name=data["name"], description=data.get("description", ""), author=user)
        questions_data = data.pop("questions")
        order = 0
        for question_data in questions_data:
            if question_data["type"] > 1:
                continue
            order += 1
            question_type = "select" if question_data["type"] == 0 else "multiselect"
            question = Question.objects.create(test=test, type=question_type, name=question_data["name"], order=order)
            variants_data = question_data.pop("answers")
            for variant_data in variants_data:
                Variant.objects.create(question=question, text=variant_data["value"],
                                       score=variant_data.get("point_value", 0), ind_edu_program_text="")
    except (KeyError, TypeError):
        is_load = False
    return is_load


def download_docx(test):
    document = Document()
    document.add_heading(test.name, 0)
    document.add_paragraph(test.description)

    for question in test.questions.all():
        question_heading = document.add_heading(f"{question.name}", 1)
        question_heading.paragraph_format.space_after = Pt(12)

        for variant in question.variants.all():
            variant_paragraph = document.add_paragraph(variant.text, style="List Bullet")
            variant_paragraph.add_run("\nКоличество баллов: ").italic = True
            variant_paragraph.add_run(str(variant.score))
            variant_paragraph.add_run("\nИнтерпретация: ").italic = True
            variant_paragraph.add_run(f"{variant.ind_edu_program_text}\n")

    with NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
        file_path = tmp.name
        document.save(file_path)

    response = FileResponse(open(file_path, 'rb'), as_attachment=True)

    return response
