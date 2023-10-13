from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string

from consultations.models import Consultation
from core.celery import app


@app.task
def send_successful_consultation_creation_mail(consultation_id: int):
    consultation = Consultation.objects.filter(pk=consultation_id).select_related("specialist__user").first()
    send_mail(
        subject="Запись на консультацию в Детский Сад КФУ",
        message="",
        html_message=render_to_string("consultations/success_mail.html", context={"consultation": consultation}),
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[consultation.email]
    )
