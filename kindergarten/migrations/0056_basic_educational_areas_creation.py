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
    existing_educational_area_titles = EducationalArea.objects.filter(title__in=education_area_titles).values_list(
        "title", flat=True
    )
    educational_areas = [
        EducationalArea(title=title) for title in education_area_titles if title not in existing_educational_area_titles
    ]
    EducationalArea.objects.bulk_create(educational_areas)


class Migration(migrations.Migration):
    dependencies = [
        ("kindergarten", "0055_alter_courseeventtask_course_event"),
    ]

    operations = [migrations.RunPython(create_educational_areas)]
