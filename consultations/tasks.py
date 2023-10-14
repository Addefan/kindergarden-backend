from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string

from consultations.models import Consultation
from core.celery import app


def send_success_mail(consultation: Consultation, recipient: str, html_file_name: str) -> None:
    send_mail(
        subject="Запись на консультацию в Детский Сад КФУ",
        message="",
        html_message=render_to_string(f"consultations/{html_file_name}", context={"consultation": consultation}),
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[recipient]
    )


@app.task
def send_successful_consultation_creation_mail(consultation_id: int):
    consultation = Consultation.objects.filter(pk=consultation_id).select_related("specialist__user").first()
    send_success_mail(consultation, consultation.email, "parent_mail.html")
    send_success_mail(consultation, consultation.specialist.user.email, "specialist_mail.html")
