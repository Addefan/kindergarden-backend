from django.db import migrations

from kindergarten.models import EducationalArea

education_area_titles = (
    "Познавательное развитие (АОП Стребелева)",
    "Изобразительная деятельность (Художественно-эстетическое развитие)",
    "Физическое развитие",
    "Речевое развитие",
    "Музыкальное воспитание",
    "Развитие коммуникативных навыков",
)


def create_educational_areas(apps, schema_editor):
    for edu_area_title in education_area_titles:
        EducationalArea.objects.get_or_create(title=edu_area_title)


class Migration(migrations.Migration):
    dependencies = [
        ("kindergarten", "0055_alter_courseeventtask_course_event"),
    ]

    operations = [migrations.RunPython(create_educational_areas)]
