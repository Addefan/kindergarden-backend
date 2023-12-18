from django.db.models import TextChoices


class StatusChoices(TextChoices):
    absent = "Н", "Н"
    sick = "Б", "Б"
    attended = "П", "П"
