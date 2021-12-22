import os

from django.conf import settings
from django.core.mail import send_mail
from django.templatetags.static import static

from core.celery import app
from users.models import BaseUser

module_dir = os.path.dirname(__file__)  # get current directory
file_path = os.path.join(module_dir, 'templates/email.html')
SMTP_EMAIL_HTML = open(file_path, 'r', encoding='utf8').read()


@app.task
def send_smtp(email: str, confirm_code: str):
    subject = 'Подтвердите ваш аккаунт'
    user = BaseUser.objects.get(email=email)
    html = SMTP_EMAIL_HTML \
        .replace('${KPFU_LOGO}', static('KPFU_LOGO.jpeg')) \
        .replace('${CONFIRM_CODE}', confirm_code) \
        .replace('${BACKEND_HOST}', settings.BACKEND_HOST) \
        .replace('${FRONTEND_HOST}', settings.FRONTEND_HOST) \
        .replace('${first_name}', user.first_name)
    print(html)
    email_from = settings.EMAIL_HOST_USER
    recipient = [email]
    send_mail(subject, "", email_from, recipient, html_message=html)
