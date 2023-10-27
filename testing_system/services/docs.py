import io
import json
from tempfile import NamedTemporaryFile

from django.http import FileResponse, HttpResponse
from docx import Document
from docx.shared import Pt

from testing_system.models import Test, Question, Variant, Session


def add_attribute(variant_paragraph, attr, value):
    variant_paragraph.add_run(f"\n{attr}: ").italic = True
    variant_paragraph.add_run(f"{value}")


def download_json(data):
    json_string = json.dumps(data)
    with NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        file_path = tmp.name
        with open(file_path, "w") as json_file:
            json_file.write(json_string)
    response = FileResponse(open(file_path, "rb"), as_attachment=True)
    return response


def import_json(data, user):
    is_load = True
    variants = []
    questions = []

    try:
        test = Test.objects.create(name=data["name"], description=data.get("description", ""), author=user)
        questions_data = data.pop("questions")
        question_order = 1
        for question_data in questions_data:
            if question_data["type"] > 1:
                continue
            question_type = "select" if question_data["type"] == 0 else "multiselect"
            questions.append(
                Question(
                    test=test,
                    type=question_type,
                    name=question_data["name"],
                    order=question_order,
                    is_required=question_data.get("is_required", True),
                )
            )
            question_order += 1
            variants_data = question_data.pop("answers")
            variant_order = 0
            for variant_data in variants_data:
                variants.append(
                    Variant(
                        question=questions[-1],
                        text=variant_data["value"],
                        score=variant_data.get("point_value", 0),
                        ind_edu_program_text="",
                        interpretation_text="",
                        order=variant_order,
                    )
                )
                variant_order += 1
    except (KeyError, TypeError) as e:
        is_load = False
    else:
        Question.objects.bulk_create(questions)
        Variant.objects.bulk_create(variants)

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
            add_attribute(variant_paragraph, "Количество баллов", variant.score)
            add_attribute(variant_paragraph, "Интерпретация", variant.ind_edu_program_text)
            add_attribute(variant_paragraph, "Заключение", (variant.interpretation_text or "") + "\n")

    with NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
        file_path = tmp.name
        document.save(file_path)

    response = FileResponse(open(file_path, "rb"), as_attachment=True)

    return response


def download_text_docx(request, session_id, heading, content_field, filename_prefix):
    session = Session.objects.get(id=session_id)

    doc = Document()

    doc.add_heading(heading, 0)
    doc.add_paragraph(getattr(session, content_field))

    output = io.BytesIO()
    doc.save(output)

    filename = f"{filename_prefix}_{session.test.slug}.docx"

    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    response.write(output.getvalue())

    return response
