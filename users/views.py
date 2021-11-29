import http

import rest_framework.views
from django.contrib.auth import authenticate, get_user_model
from django.core.exceptions import ObjectDoesNotExist, BadRequest
from django.shortcuts import render

# Create your views here.
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import viewsets
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.decorators import action
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.request import Request
from rest_framework.response import Response
from core.defaults.pagination import DefaultPagination
from core.serializers import ExceptionSerializer
from users.models import BaseUser, RegistrationCode, AccountConfirm
from users.permissions import UsersPermissions
from users.serializers import TokenSerializer, LoginSerializer, CreateUserSerializer, UserSerializer, \
    ConfirmCodeSerializer
from users.tasks import send_smtp


class UsersViewSet(viewsets.ModelViewSet):
    """
    ViewSet with user model
    """
    queryset = get_user_model().objects
    serializer_class = UserSerializer

    permission_classes = (UsersPermissions,)
    authentication_classes = (TokenAuthentication,)

    filter_backends = (OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination
    search_fields = ('=id', 'email', 'first_name', 'last_name', 'patronymic')
    ordering_fields = ('id', 'email', 'first_name', 'last_name', 'patronymic', 'date_joined')
    ordering = ('id',)

    @swagger_auto_schema(
        operation_description='User creating',
        responses={
            200: openapi.Response('Successful creation response', CreateUserSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),
        }
    )
    def create(self, request: Request, *args, **kwargs) -> Response:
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
            serializer.validated_data['role'] = "superuser"
            user = serializer.save()

        account_confirm = AccountConfirm.objects.create(user=user)
        account_confirm.refresh_from_db()
        send_smtp.delay(serializer.data['email'], account_confirm.confirm_code)

        serializer = self.get_serializer(user)
        return Response(serializer.data, status=http.HTTPStatus.CREATED)

    @swagger_auto_schema(
        operation_description='User AAA. Add received token to header [Authorization: Token TOKEN]',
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
        AAA. Add received token to header:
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

        user_token, created = Token.objects.get_or_create(user=user)

        serializer = TokenSerializer(data={
            'token': user_token.key,
            'user_id': user_token.user.pk,
            'first_name': user.first_name,
            'last_name': user.last_name,
        })
        serializer.is_valid(raise_exception=True)
        return Response(serializer.data)

    @swagger_auto_schema(
        operation_description='User token deleting to logout',
        responses={
            200: openapi.Response('Successful authentication response', UserSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    @action(
        methods=['post'],
        detail=False,
        url_path='logout',
        url_name='logout',
        authentication_classes=(TokenAuthentication,),
        permission_classes=(UsersPermissions,),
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
        user = BaseUser.objects.get(accountconfirm__confirm_code=serializer.validated_data['confirm_code'])
        user.is_email_confirmed = True
        user.save()
        return Response(status=http.HTTPStatus.OK)
