from django.db.models import QuerySet


def create_questions_dict(qs: QuerySet) -> list:
    result = []
    for question in qs:
        result.append({
            "name": question.name,
            "type": question.type,
            "variants": question.variants.values_list("id", flat=True),
        })

    return result
