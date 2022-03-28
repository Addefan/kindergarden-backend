import http

from django.contrib.auth import authenticate, get_user_model
# Create your views here.
from django.core.exceptions import ObjectDoesNotExist
from django.http import Http404
from django.utils import timezone
from drf_yasg import openapi
from drf_yasg.openapi import Schema
from drf_yasg.utils import swagger_auto_schema
from rest_framework import viewsets, status
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.decorators import action
from rest_framework.exceptions import AuthenticationFailed, APIException
from rest_framework.permissions import AllowAny, IsAuthenticated, OR
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from core.defaults.permissions import IsSpecialist, IsSupervisor, IsSuperuser
from core.serializers import ExceptionSerializer
from staff.models import Specialist
from staff.serializers import SpecialistSerializer
from users.models import RegistrationCode, AccountConfirm, BaseUser
from users.serializers import TokenSerializer, LoginSerializer, CreateUserSerializer, UserSerializer, \
    ConfirmCodeSerializer, ProfileSerializer, PasswordSerializer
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

        if not user.is_active:
            raise AuthenticationFailed(
                detail="На вашу почту отправлено письмо. Необходимо подтвердить почту, перейдя по ссылке в письме.")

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
        profile = ProfileSerializer(data={
            "id": request.user.id,
            "first_name": request.user.first_name,
            "last_name": request.user.last_name,
            "patronymic": "" if request.user.patronymic in [None, ""] else request.user.patronymic,
            "role": request.user.role,
            "email": request.user.email,
        })
        profile.is_valid(raise_exception=True)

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

    def patch(self, request: Request, format=None):
        try:
            instance = Specialist.objects.get(user=request.user)
            serializer = SpecialistSerializer(instance, data=request.data, partial=True)
            # TODO: release update for specialist
        except:
            pass

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        if getattr(instance, '_prefetched_objects_cache', None):
            # If 'prefetch_related' has been applied to a queryset, we need to
            # forcibly invalidate the prefetch cache on the instance.
            instance._prefetched_objects_cache = {}

        return Response(serializer.data)

    def perform_update(self, serializer):
        serializer.save()

    def partial_update(self, request, *args, **kwargs):
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)
