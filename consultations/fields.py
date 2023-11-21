from drf_yasg import openapi
from rest_framework import serializers


class AppointmentJSONField(serializers.JSONField):
    class Meta:
        swagger_schema_fields = {
            "type": openapi.TYPE_OBJECT,
            "required": [],
            "properties": {
                "id": {
                    "title": "ID",
                    "description": "",
                    "type": openapi.TYPE_INTEGER,
                },
                "type": {
                    "title": "Тип записи",
                    "description": "",
                    "type": openapi.TYPE_STRING,
                },
                "start_time": {"title": "Старт записи", "description": "", "type": openapi.TYPE_STRING},
                "end_time": {"title": "Конец записи", "description": "", "type": openapi.TYPE_STRING},
                "full_name": {"title": "Имя отправителя заявки", "description": "", "type": openapi.TYPE_STRING},
            },
        }
