import http

from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth import login as log_in, logout as log_out
from django.core.exceptions import ObjectDoesNotExist
from django.http import Http404
from django.shortcuts import redirect
from django.utils import timezone
from drf_excel.renderers import XLSXRenderer
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import viewsets, status, mixins
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.decorators import action
from rest_framework.exceptions import AuthenticationFailed, APIException
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from core.defaults.permissions import IsSpecialist, IsSupervisor, IsSuperuser
from core.serializers import ExceptionSerializer
from kindergarten.models import CourseTimetableEvent, Lesson
from staff.models import Specialist
from staff.serializers import SpecialistSerializer, NotNestedSpecialistSerializer
from users.models import RegistrationCode, AccountConfirm, BaseUser
from users.serializers import TokenSerializer, LoginSerializer, CreateUserSerializer, UserSerializer, \
    ConfirmCodeSerializer, ProfileSerializer, PasswordSerializer, SpecialistTimetableSerializer, \
    SpecialistTimetableExportExcelSerializer
from users.services import update_specialist_experience
from users.tasks import send_smtp


class AuthViewSet(viewsets.GenericViewSet):
    """
    ViewSet with user model
    """
    queryset = get_user_model().objects
    serializer_class = UserSerializer

    permission_classes = (AllowAny,)

    @swagger_auto_schema(
        operation_description='User signup',
        responses={
            200: openapi.Response('Successful signup response', CreateUserSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),
        }
    )
    @action(
        methods=['post'],
        detail=False,
        url_path='signup',
        url_name='signup',
        serializer_class=CreateUserSerializer,
    )
    def signup(self, request: Request, *args, **kwargs) -> Response:
        serializer = CreateUserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if serializer.validated_data.get('code') is not None:
            serializer.validated_data['role'] = "specialist"
            code = serializer.validated_data.pop('code')
            user = serializer.save()
            registration_code = RegistrationCode.objects.get(code=code)
            registration_code.used = True
            registration_code.save()
        else:
            serializer.validated_data['role'] = "parent"
            user = serializer.save()

        account_confirm = AccountConfirm.objects.create(user=user)
        account_confirm.refresh_from_db()
        send_smtp.delay(serializer.data['email'], account_confirm.confirm_code)

        serializer = self.get_serializer(user)
        return Response(serializer.data, status=http.HTTPStatus.CREATED)

    @swagger_auto_schema(
        operation_description='User Authentication. Add received token to header [Authorization: Token TOKEN]',
        responses={
            200: openapi.Response('Successful authentication response', TokenSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),
            401: openapi.Response('Invalid credentials response', ExceptionSerializer),
        }
    )
    @action(
        methods=['post'],
        detail=False,
        url_path='login',
        url_name='login',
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
        user = authenticate(email=serializer.data['email'], password=serializer.data['password'])

        if not user:
            raise AuthenticationFailed()

        if next := request.GET.get('next'):
            return redirect(next)

        if not user.is_active:
            raise AuthenticationFailed(
                detail="На вашу почту отправлено письмо. Необходимо подтвердить почту, перейдя по ссылке в письме.")

        if user.last_login is None:
            log_in(request, user)
            log_out(request)

        user_token, created = Token.objects.get_or_create(user=user)

        serializer = TokenSerializer(data={
            'token': user_token.key,
            'user_id': user_token.user.pk,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'role': user.role
        })
        serializer.is_valid(raise_exception=True)
        return Response(serializer.data)

    @swagger_auto_schema(
        operation_description='User token deleting to logout',
        responses={
            200: openapi.Response('Successful logout response', UserSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    @action(
        methods=['post'],
        detail=False,
        url_path='logout',
        url_name='logout',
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

    @swagger_auto_schema(
        operation_description='User mail confirmation',
        responses={
            200: openapi.Response('Successful logout response', None),  # empty body returned
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    @action(
        methods=['post'],
        detail=False,
        url_path='confirm',
        url_name='confirm',
        authentication_classes=(),
        permission_classes=(),
        serializer_class=ConfirmCodeSerializer
    )
    def confirm(self, request: Request, *args, **kwargs) -> Response:
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ac = AccountConfirm.objects.filter(confirm_code=serializer.validated_data['confirm_code'],
                                           expires__gt=timezone.now())[0]
        user = ac.user
        user.is_email_confirmed = True
        user.save()
        return Response(status=http.HTTPStatus.OK)


class ProfileAPIView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    @swagger_auto_schema(
        operation_description='Get current user',
        responses={
            200: openapi.Response('Successful response', ProfileSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    def get(self, request: Request, format=None):
        profile = ProfileSerializer({
            "id": request.user.id,
            "first_name": request.user.first_name,
            "last_name": request.user.last_name,
            "patronymic": "" if request.user.patronymic in [None, ""] else request.user.patronymic,
            "role": request.user.role,
            "email": request.user.email,
            "child_set": [] if request.user.role != "parent" else list(request.user.child_set.all()),
        })

        return Response(data=profile.data)

    @swagger_auto_schema(
        operation_description='Password change',
        request_body=PasswordSerializer,
        responses={
            200: openapi.Response('Successful response', None),
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    def put(self, request: Request, format=None):
        password_serializer = PasswordSerializer(data=request.data)
        password_serializer.is_valid(raise_exception=True)
        Token.objects.filter(user=request.user).delete()  # delete all existing tokens after password change
        if request.user.check_password(password_serializer.validated_data['password']):
            raise APIException(detail="Нельзя изменить пароль на текущий", code=400)
        request.user.set_password(password_serializer.validated_data['password'])
        request.user.save()
        return Response({}, status=status.HTTP_200_OK)


class ProfileSpecialistAPIView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsSpecialist | IsSupervisor | IsSuperuser,)

    @swagger_auto_schema(
        operation_description='Current user specialist info',
        responses={
            200: openapi.Response('Successful response', SpecialistSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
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
        operation_description='Create specialist info for current user',
        request_body=SpecialistSerializer,
        responses={
            200: openapi.Response('Successful response', SpecialistSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),
        }
    )
    def post(self, request: Request, format=None):
        serializer = SpecialistSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(data=serializer.data)

    @swagger_auto_schema(
        operation_description='Create specialist info for current user. Only changed fields need to be saved',
        request_body=NotNestedSpecialistSerializer,
        responses={
            200: openapi.Response('Successful response', SpecialistSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),
        }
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

    @swagger_auto_schema(
        operation_description='Current user specialist timetable',
        responses={
            200: openapi.Response('Successful response', SpecialistTimetableSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    def list(self, request: Request, *args, **kwargs):
        try:
            specialist = Specialist.objects.get(user=request.user)
            start_date = request.query_params.get('start_date')
            end_date = request.query_params.get('end_date')

            fields = request.query_params.getlist('fields')

            queryset = Lesson.objects.filter(specialist=specialist).prefetch_related('child')\
                .prefetch_related('group').prefetch_related('educational_area')\
                .prefetch_related('organized_educational_activities').order_by('start_date')

            queryset = queryset.filter(start_date__gte=start_date) if start_date else queryset
            queryset = queryset.filter(start_date__lte=end_date) if end_date else queryset
            serializer = SpecialistTimetableSerializer(queryset, many=True)
            return Response(data=serializer.data)
        except ObjectDoesNotExist:
            raise Http404()


class SpecialistTimetableExportExcelAPIView(mixins.ListModelMixin, viewsets.GenericViewSet):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsSpecialist,)
    renderer_classes = (XLSXRenderer,)
    filename = 'export.xlsx'
    serializer_class = SpecialistTimetableExportExcelSerializer

    column_header = {
        'titles': [
            'Дата',
            'Время',
            'Название',
            'ФИО или группа',
            'Образовательная область'
        ],
        'column_width': [15, 15, 50, 50],
        'height': 15,
    }

    body = {
        'alignment': {
            'horizontal': 'center',
            'vertical': 'center',
            'wrapText': True,
            'shrink_to_fit': True,
        },
        'height': 15
    }

    @swagger_auto_schema(
        operation_description='Current user specialist timetable',
        responses={
            200: openapi.Response('Successful response', SpecialistTimetableExportExcelSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    def list(self, request: Request, *args, **kwargs):
        try:
            specialist = Specialist.objects.get(user=request.user)
            start_date = request.query_params.get('start_date')
            end_date = request.query_params.get('end_date')

            queryset = Lesson.objects.filter(specialist=specialist).prefetch_related('child')\
                .prefetch_related('group').order_by('start_date').all()

            queryset = queryset.filter(start_date__gte=start_date) if start_date else queryset
            queryset = queryset.filter(start_date__lte=end_date) if end_date else queryset

            serializer = SpecialistTimetableExportExcelSerializer(queryset, many=True)
            return Response(data=serializer.data)
        except ObjectDoesNotExist:
            raise Http404()
