from django.urls import reverse
from rest_framework.authtoken.models import Token

CONTENT_TYPE_JSON = "application/json"
CONTENT_TYPE_DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
CONTENT_TYPE_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def auth_client(client, user_for_specialist_creation):
    token = Token.objects.create(user=user_for_specialist_creation)
    client.get(f"{reverse('auth_user')}?token={token.key}")
