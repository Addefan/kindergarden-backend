import json
from tempfile import NamedTemporaryFile

from django.http import FileResponse

from testing_system.models import Test, Question, Variant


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
