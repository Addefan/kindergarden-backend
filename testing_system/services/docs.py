import io
import itertools
import json
import operator
from datetime import date
from tempfile import NamedTemporaryFile
from typing import Optional

from django.db.models import Prefetch, QuerySet, Q
from django.http import FileResponse, HttpResponse
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from openpyxl.styles import Alignment
from openpyxl.utils import get_column_letter
from openpyxl.workbook import Workbook

from children.models import Child
from staff.models import Specialist
from testing_system.enums import Headers
from testing_system.models import Test, Question, Variant, Session, Answer, AnswerVariant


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
    response["Content-Type"] = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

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


def download_xlsx(test: Test, specialist: Specialist | None):
    sessions = (
        test.sessions.order_by("started_at")
        .select_related("child")
        .prefetch_related(Prefetch("answer_set", queryset=Answer.objects.filter(test=test)))
        .prefetch_related(
            "test",
            "test__questions",
            "test__questions__variants",
            "answer_set__answervariant_set",
            "answer_set__answervariant_set__variant__question",
        )
        .all()
    )
    if specialist:
        sessions = sessions.filter(child__group__in=specialist.group_set.all())
    workbook = Workbook()
    sheet = workbook.active

    for col_num, header in enumerate(map(operator.attrgetter("value"), Headers), 1):
        col_letter = get_column_letter(col_num)
        cell = sheet.cell(row=1, column=col_num, value=header)
        cell.alignment = Alignment(horizontal="center")  # выравнивание header'а по центру
        sheet.column_dimensions[col_letter].width = len(header) + 2

    row_num = 2

    for session in sessions:
        child = session.child
        full_name = " ".join([child.last_name or "", child.first_name or "", child.patronymic or ""])

        sheet.cell(row=row_num, column=1, value=full_name)
        sheet.cell(row=row_num, column=2, value=session.started_at.strftime("%d %B %Y"))
        sheet.cell(row=row_num, column=3, value=session.test.name)
        sheet.cell(row=row_num, column=4, value=session.score_count)
        sheet.cell(row=row_num, column=5, value=session.interpretation_text)
        sheet.cell(row=row_num, column=6, value=session.ind_edu_program_text)

        questions = session.test.questions.all()
        answers = session.answer_set.all()
        answers_list = list(itertools.chain(*[answer.answervariant_set.all() for answer in answers]))

        for question in questions:
            answer_texts = [
                answer_variant.variant_text
                for answer_variant in answers_list
                if answer_variant.variant.question == question
            ]
            answer_text = ";".join(answer_texts)

            sheet.cell(row=row_num, column=7, value=question.name).alignment = Alignment(horizontal="left")
            sheet.cell(row=row_num, column=8, value=answer_text).alignment = Alignment(horizontal="left")

            row_num += 1

        row_num += 1  # пустая строка между сессиями

    for col_num in range(1, len(Headers) + 1):
        col_letter = get_column_letter(col_num)
        column = sheet.column_dimensions[col_letter]
        column.alignment = Alignment(horizontal="left")  # выравнивание контента по левому краю

    return workbook


def create_session_conclusion_sides_zip(session: Session) -> itertools.zip_longest:
    """Returns itertools.zip_longest where strong and weak sides are zipped"""

    max_scores: dict[int, int] = {}
    for question in session.test.questions.all():
        scores = [variant.score for variant in question.variants.all()]
        max_scores[question.id] = max(scores)

    answers = session.answer_set.all()
    strong_sides: list[AnswerVariant] = []
    weak_sides: list[AnswerVariant] = []
    for answer in answers:
        for ans_var in answer.answervariant_set.all():
            if ans_var.variant.interpretation_text:
                if max_scores.get(ans_var.variant.question.id) == ans_var.variant.score:
                    strong_sides.append(ans_var.variant.interpretation_text)
                else:
                    weak_sides.append(ans_var.variant.interpretation_text)

    return itertools.zip_longest(strong_sides, weak_sides)


def create_session_conclusion_tabel(
    document: Document, test: Test, sides: itertools.zip_longest | tuple = (), session: Session = None
) -> None:
    test_title = document.add_heading(test.name, level=2)
    test_title.paragraph_format.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    table = document.add_table(rows=1, cols=2)
    header_cells = table.rows[0].cells
    header_cells[0].paragraphs[0].add_run("Сильные стороны").bold = True
    header_cells[1].paragraphs[0].add_run("Слабые стороны").bold = True
    for strong_side, weak_side in sides:
        new_row_cells = table.add_row().cells
        new_row_cells[0].text = strong_side or ""
        new_row_cells[1].text = weak_side or ""

    if not sides:
        new_row_cells = table.add_row().cells
        new_row_cells[0].text = "-"
        new_row_cells[1].text = "-"

    if session:
        document.add_heading(f"Количество баллов: {session.score_count}", level=3)
    document.add_paragraph()  # пустая строка перед новым заключением


def create_conclusions_docx(child: Child, sessions: QuerySet[Session]) -> io.BytesIO:
    document = Document()

    main_heading = document.add_heading("Заключение по результатам диагностического обследования")
    main_heading.paragraph_format.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    document.add_paragraph(
        f"\nФИО ребенка: {' '.join((child.last_name or '', child.first_name or '', child.patronymic or ''))}\n"
        f"Дата рождения: {child.birthdate.strftime('%d/%m/%Y')}\n"
        f"Дата обследования: \n"
        f"Хронологический возраст: {(date.today() - child.birthdate).days // 365}\n"
        f"Специалист: \n"
        f"Другая информация: \n"
        f"Характеристика ребенка: \n"
        f"Состояние слуха: \n"
        f"Состояние зрения: \n"
    )

    for session in sessions:
        sides = create_session_conclusion_sides_zip(session=session)
        create_session_conclusion_tabel(document=document, test=session.test, sides=sides, session=session)

    passed_tests = [session.test.id for session in sessions]
    not_passed_tests = Test.objects.filter(Q(is_main=True) & ~Q(id__in=passed_tests))
    for test in not_passed_tests:
        create_session_conclusion_tabel(document=document, test=test)

    result = io.BytesIO()
    document.save(result)

    return result
