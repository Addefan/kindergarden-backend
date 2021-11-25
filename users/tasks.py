import os

from django.conf import settings
from django.core.mail import send_mail

from core.celery import app

module_dir = os.path.dirname(__file__)  # get current directory
file_path = os.path.join(module_dir, 'templates/email.html')
SMTP_EMAIL_HTML = open(file_path, 'r', encoding='utf8').read()


@app.task
def send_smtp(email: str, confirm_code: str):
    subject = 'Подтвердите ваш аккаунт'
    html = SMTP_EMAIL_HTML.replace('${confirm_code}', confirm_code).replace('${base_host}', settings.BASE_HOST)
    email_from = settings.EMAIL_HOST_USER
    recipient = [email]
    send_mail(subject, "", email_from, recipient, html_message=html)
