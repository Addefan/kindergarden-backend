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
from rest_framework.response import Response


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
