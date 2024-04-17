from django.core.mail import send_mail
from django.template.loader import render_to_string

from core import settings
from core.celery import app


@app.task
def send_accepted_application_notifications(recipients):
    send_mail(
        subject="Заявка на участие в конкурсе «Импульс достижений»",
        message="",
        html_message=render_to_string(f"testing_system/mail/application_success_email.html"),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=recipients,
    )
