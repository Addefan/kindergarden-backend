from django.contrib.auth import authenticate, get_user_model, login
from django.contrib.auth import login as log_in, logout as log_out
from django.core.exceptions import ObjectDoesNotExist
from django.http import Http404, HttpResponseRedirect
from django.shortcuts import redirect
from django.views.decorators.csrf import csrf_exempt
from drf_excel.mixins import XLSXFileMixin
from drf_excel.renderers import XLSXRenderer
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import viewsets, status, mixins
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.decorators import action
from rest_framework.exceptions import AuthenticationFailed, APIException, ParseError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from urllib.parse import urlencode

from django.conf import settings
from core.defaults.permissions import IsSpecialist, IsSupervisor, IsSuperuser
from core.serializers import ExceptionSerializer
from kindergarten.models import Lesson
from staff.models import Specialist
from staff.serializers import SpecialistSerializer, NotNestedSpecialistSerializer
from users.serializers import (
    TokenSerializer,
    LoginSerializer,
    UserSerializer,
    ProfileSerializer,
    PasswordSerializer,
    SpecialistTimetableSerializer,
    SpecialistTimetableExportExcelSerializer,
)
from users.services import (
    update_specialist_experience,
    get_user_from_unienv,
    get_profile_from_unienv,
    get_token_from_unienv,
    get_redirect_uri,
    COLUMN_HEADER_SPECIALIST_TIMETABLE,
    BODY_SPECIALIST_TIMETABLE,
    add_titles_to_column_header,
)
from users.utils import is_valid_date


def get_authorization_start_url(request) -> HttpResponseRedirect:
    params = {
        "response_type": "code",
        "client_id": settings.UNIENV_CLIENT_ID,
        "redirect_uri": get_redirect_uri(request),
    }

    query_string = urlencode(params)
    authorization_url = f"{settings.UNIENV_HOST}/oauth/authorize/?{query_string}"

    return HttpResponseRedirect(authorization_url)


@csrf_exempt
def oauth_callback(request) -> HttpResponseRedirect:
    code = request.GET.get("code")

    if code:
        token = get_token_from_unienv(request, code)
        profile = get_profile_from_unienv(token)
        user = get_user_from_unienv(profile)
        if user:
            login(request, user, backend="django.contrib.auth.backends.ModelBackend")
            token, is_created = Token.objects.get_or_create(user=user)
            return HttpResponseRedirect(f"{settings.FRONTEND_HOST}/?token={token}")

    return HttpResponseRedirect(f"{settings.LOGIN_URL}")


class AuthViewSet(viewsets.GenericViewSet):
    """
    ViewSet with user model
    """

    queryset = get_user_model().objects
    serializer_class = UserSerializer

    permission_classes = (AllowAny,)

    @swagger_auto_schema(
        operation_description="User Authentication. Add received token to header [Authorization: Token TOKEN]",
        responses={
            200: openapi.Response("Successful authentication response", TokenSerializer),
            400: openapi.Response("Bad request response", ExceptionSerializer),
            401: openapi.Response("Invalid credentials response", ExceptionSerializer),
        },
    )
    @action(
        methods=["post"],
        detail=False,
        url_path="login",
        url_name="login",
        serializer_class=LoginSerializer,
    )
    def login(self, request: Request, *args, **kwargs) -> Response:
        """
        Authentication. Add received token to header:
            Authorization: Token <TOKEN>

        :param request: Http Request sent by user
        :type request: Request
        :raises AuthenticationFailed: Incorrect credentials:
        :return: returns Http Response with token and user info
        :rtype: Response
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(email=serializer.data["email"], password=serializer.data["password"])

        if not user:
            raise AuthenticationFailed()

        if next := request.GET.get("next"):
            return redirect(next)

        if not user.is_active:
            raise AuthenticationFailed(
                detail="На вашу почту отправлено письмо. Необходимо подтвердить почту, перейдя по ссылке в письме."
            )

        if user.last_login is None:
            log_in(request, user)
            log_out(request)

        user_token, created = Token.objects.get_or_create(user=user)

        serializer = TokenSerializer(
            data={
                "token": user_token.key,
                "user_id": user_token.user.pk,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "role": user.role,
            }
        )
        serializer.is_valid(raise_exception=True)
        return Response(serializer.data)

    @swagger_auto_schema(
        operation_description="User token deleting to logout",
        responses={
            200: openapi.Response("Successful logout response", UserSerializer),
            400: openapi.Response("Bad request response", ExceptionSerializer),
        },
    )
    @action(
        methods=["post"],
        detail=False,
        url_path="logout",
        url_name="logout",
        authentication_classes=(TokenAuthentication,),
        permission_classes=(IsAuthenticated,),
    )
    def logout(self, request: Request, *args, **kwargs) -> Response:
        """
        Token deleting to logout user

        :param request: Http Request sent by user
        :type request: Request
        :return: returns Http Response with user info
        :rtype: Response
        """
        Token.objects.get(user=request.user).delete()
        return Response(UserSerializer(instance=request.user).data)


class ProfileAPIView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    @swagger_auto_schema(
        operation_description="Get current user",
        responses={
            200: openapi.Response("Successful response", ProfileSerializer),
            400: openapi.Response("Bad request response", ExceptionSerializer),
        },
    )
    def get(self, request: Request, format=None):
        profile = ProfileSerializer(
            {
                "id": request.user.id,
                "first_name": request.user.first_name,
                "last_name": request.user.last_name,
                "patronymic": "" if request.user.patronymic in [None, ""] else request.user.patronymic,
                "role": request.user.role,
                "email": request.user.email,
                "child_set": [] if request.user.role != "parent" else list(request.user.child_set.all()),
                "photo_url": request.user.photo_url,
            }
        )

        return Response(data=profile.data)

    @swagger_auto_schema(
        operation_description="Password change",
        request_body=PasswordSerializer,
        responses={
            200: openapi.Response("Successful response", None),
            400: openapi.Response("Bad request response", ExceptionSerializer),
        },
    )
    def put(self, request: Request, format=None):
        password_serializer = PasswordSerializer(data=request.data)
        password_serializer.is_valid(raise_exception=True)
        Token.objects.filter(user=request.user).delete()  # delete all existing tokens after password change
        if request.user.check_password(password_serializer.validated_data["password"]):
            raise APIException(detail="Нельзя изменить пароль на текущий", code=400)
        request.user.set_password(password_serializer.validated_data["password"])
        request.user.save()
        return Response({}, status=status.HTTP_200_OK)


class ProfileSpecialistAPIView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsSpecialist | IsSupervisor | IsSuperuser,)

    @swagger_auto_schema(
        operation_description="Current user specialist info",
        responses={
            200: openapi.Response("Successful response", SpecialistSerializer),
            400: openapi.Response("Bad request response", ExceptionSerializer),
        },
    )
    def get(self, request: Request, format=None):
        try:
            specialist = Specialist.objects.get(user=request.user)
            specialist = update_specialist_experience(specialist)
            serializer = SpecialistSerializer(specialist)
            return Response(data=serializer.data)
        except ObjectDoesNotExist:
            raise Http404()

    @swagger_auto_schema(
        operation_description="Create specialist info for current user",
        request_body=SpecialistSerializer,
        responses={
            200: openapi.Response("Successful response", SpecialistSerializer),
            400: openapi.Response("Bad request response", ExceptionSerializer),
        },
    )
    def post(self, request: Request, format=None):
        serializer = SpecialistSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(data=serializer.data)

    @swagger_auto_schema(
        operation_description="Create specialist info for current user. Only changed fields need to be saved",
        request_body=NotNestedSpecialistSerializer,
        responses={
            200: openapi.Response("Successful response", SpecialistSerializer),
            400: openapi.Response("Bad request response", ExceptionSerializer),
        },
    )
    def patch(self, request: Request, format=None):
        instance = Specialist.objects.get(user=request.user)
        serializer = NotNestedSpecialistSerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        instance.refresh_from_db()
        return Response(data=SpecialistSerializer(instance).data)


class SpecialistTimetableAPIView(mixins.ListModelMixin, viewsets.GenericViewSet):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsSpecialist,)
    serializer_class = SpecialistTimetableSerializer

    @swagger_auto_schema(
        operation_description="List of specialist lessons for the timetable",
        responses={
            200: openapi.Response("Successful response", SpecialistTimetableSerializer),
            400: openapi.Response("Bad request response", ExceptionSerializer),
        },
    )
    def list(self, request: Request, *args, **kwargs):
        try:
            start_date = request.query_params.get("start_date")
            end_date = request.query_params.get("end_date")

            if start_date and not is_valid_date(start_date) or end_date and not is_valid_date(end_date):
                raise ParseError(detail="Несуществующая дата в параметре start_date или end_date")

            specialist = Specialist.objects.get(user=request.user)
            queryset = (
                Lesson.objects.filter(specialist=specialist)
                .select_related("child", "group", "educational_area")
                .prefetch_related("organized_educational_activities")
                .order_by("start_date")
            )
            queryset = queryset.filter(start_date__gte=start_date) if start_date else queryset
            queryset = queryset.filter(start_date__lte=end_date) if end_date else queryset

            serializer = self.get_serializer(queryset, many=True)
            return Response(data=serializer.data)
        except ObjectDoesNotExist:
            raise Http404()


class SpecialistTimetableExportExcelAPIView(XLSXFileMixin, SpecialistTimetableAPIView):
    renderer_classes = (XLSXRenderer,)
    serializer_class = SpecialistTimetableExportExcelSerializer

    filename = "export.xlsx"
    column_header = COLUMN_HEADER_SPECIALIST_TIMETABLE
    body = BODY_SPECIALIST_TIMETABLE
    default_fields = "date,time,title,group_or_child,educational_area"

    def get_serializer_context(self):
        context = super(SpecialistTimetableExportExcelAPIView, self).get_serializer_context()
        context["fields"] = self.request.query_params.get("fields", self.default_fields).split(",")
        return context

    def get_serializer_class(self):
        return SpecialistTimetableExportExcelSerializer

    @swagger_auto_schema(
        operation_description="Позволяет получить расписание специалиста в формате XLSX",
        responses={
            200: openapi.Response("Successful response"),
            400: openapi.Response("Bad request response", ExceptionSerializer),
        },
        manual_parameters=[
            openapi.Parameter(
                "start_date",
                openapi.IN_QUERY,
                description="Начальная дата",
                type=openapi.FORMAT_DATE,
            ),
            openapi.Parameter(
                "end_date",
                openapi.IN_QUERY,
                description="Конечная дата",
                type=openapi.FORMAT_DATE,
            ),
            openapi.Parameter(
                "fields",
                openapi.IN_QUERY,
                description="Список полей, которые выберет пользователь для отображения в таблице. "
                "Допустимые параметры: title, time, date, group_or_child, educational_area. "
                "Передавать следует через запятую",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def list(self, request, *args, **kwargs):
        try:
            self.column_header = add_titles_to_column_header(
                request.query_params.get("fields", self.default_fields).split(",")
            )
        except KeyError:
            raise ParseError(detail="Переданы неправильные значения в параметре fields")

        return super().list(request)
