import datetime

from django.db.models import QuerySet

from testing_system.models import Session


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


def prepare_results(session_object: Session, formset) -> None:
    """A function for preparing results from formset answers"""
    session_object.score_count = 0
    session_object.interpretation_text = ""
    session_object.ind_edu_program_text = ""
