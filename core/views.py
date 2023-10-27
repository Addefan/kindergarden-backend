import django
from django.conf import settings
from django.contrib.auth import login
from django.core.exceptions import ObjectDoesNotExist
from django.db import connection
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from rest_framework import views, status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from sentry_sdk import capture_exception

from core.celery import app
from surveys.tasks import synchronize_surveys_task


class StatusView(views.APIView):
    @staticmethod
    def get(request):
        overall_ok = True

        try:
            with django.db.connection.cursor() as cursor:
                cursor.execute("SELECT version()")
                cursor.fetchone()
        except Exception:
            db = "fail"
            overall_ok = False
        else:
            db = "ok"

        if overall_ok:
            s = status.HTTP_200_OK
        else:
            s = status.HTTP_500_INTERNAL_SERVER_ERROR

        return Response(
            {
                "web": "ok",
                "db": db,
            },
            status=s,
        )


@csrf_exempt
def auth_admin(request):
    if request.method == "POST":
        token = request.POST.get("token")
        try:
            user = Token.objects.get(key=token).user
        except ObjectDoesNotExist as e:
            return HttpResponse(content="Bad request", status=400)

        if user.is_staff or user.is_superuser:
            login(request, user, backend=settings.AUTHENTICATION_BACKENDS[0])

        return redirect(reverse("admin:index"))


@api_view(["POST"])
@csrf_exempt
@authentication_classes([])
@permission_classes([])
def timer_worker_view(request, key: str):
    if settings.CELERY_YANDEX_SERVERLESS_KEY != key:
        return JsonResponse({"status": "error", "message": "not found"}, status=404)

    for message in request.data["messages"]:
        function = synchronize_surveys_task

        # делаем принудительное сохранение результатов (об этом ниже)
        store_result_original_value = app.conf.task_store_eager_result
        app.conf.task_store_eager_result = True

        # вызываем таск
        result = function.apply()

        # возвращаем настройки в исходное положение
        app.conf.task_store_eager_result = store_result_original_value

        # возвращаем ответ в зависимости  от успешности обработки задачи
        if not result.successful():
            capture_exception(result.info)
            return JsonResponse({"status": "error", "info": str(result.info)})

    return JsonResponse({"status": "ok"}, status=200)
