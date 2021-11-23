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
from users.models import BaseUser, RegistrationCode
from users.permissions import UsersPermissions, UsersRolePermissions
from users.serializers import TokenSerializer, LoginSerializer, CreateUserSerializer, UserSerializer, UserRoleSerializer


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
        user = serializer.save()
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
        operation_description='User role delegation',
        responses={
            200: openapi.Response('Successful authentication response', UserSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),
        }
    )
    @action(
        methods=['patch'],
        detail=True,
        url_path='roles',
        url_name='roles',
        authentication_classes=(TokenAuthentication,),
        permission_classes=(UsersRolePermissions,),
        serializer_class=UserRoleSerializer
    )
    def delegate_role(self, request: Request, *args, **kwargs) -> Response:
        """
        Changes role of user by pk
        Uses UserRolePermissions class to ensure secure update of roles

        :param request: Http Request sent by user
        :type request: Request
        :return: returns Http Response with user info
        :rtype: Response
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = get_user_model().objects.get(id=kwargs['pk'])
        if (not request.user.is_superuser) and user.role == 'admin' and request.user != user:
            raise PermissionDenied()
        user.role = serializer.data['role']
        if serializer.data['role'] == 'admin':
            user.is_staff = True
        user.save()
        return Response(UserSerializer(instance=user).data)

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
        serializer_class=UserRoleSerializer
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