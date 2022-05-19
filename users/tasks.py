from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.templatetags.static import static

from core.celery import app
from users.models import BaseUser


@app.task
def send_smtp(email: str, confirm_code: str):
    subject = 'Подтвердите ваш аккаунт. Детский сад КФУ'
    user = BaseUser.objects.get(email=email)
    html = render_to_string(
        'email.html',
        {
            'KPFU_LOGO': static('KPFU_LOGO.png'),
            'CONFIRM_CODE': confirm_code,
            'BACKEND_HOST': settings.BACKEND_HOST,
            'FRONTEND_HOST': settings.FRONTEND_HOST,
            'first_name': user.first_name
        }
    )
    email_from = settings.EMAIL_HOST_USER
    recipient = [email]
    send_mail(subject, "", email_from, recipient, html_message=html)

@app.task
def send_mail_password_changed(email: str, password: str):
    subject = 'Новый пароль. Детский сад КФУ'
    user = BaseUser.objects.get(email=email)
    html = render_to_string(
        'email_password_change.html',
        {
            'KPFU_LOGO': static('KPFU_LOGO.png'),
            'PASSWORD': password,
            'BACKEND_HOST': settings.BACKEND_HOST,
            'FRONTEND_HOST': settings.FRONTEND_HOST,
            'CREDENTIALS': user.credentials
        }
    )
    email_from = settings.EMAIL_HOST_USER
    recipient = [email]
    send_mail(subject, "", email_from, recipient, html_message=html)