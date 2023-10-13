from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string

from consultations.models import Consultation


def send_successful_consultation_creation_mail(consultation: Consultation):
    send_mail(
        subject="Запись на консультацию",
        message="",
        html_message=render_to_string("consultations/success_mail.html", context={"consultation": consultation}),
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[consultation.email]
    )
