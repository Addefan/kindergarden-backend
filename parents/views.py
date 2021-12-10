from django.shortcuts import render
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.authentication import TokenAuthentication
from rest_framework.filters import OrderingFilter, SearchFilter

from core.defaults.pagination import DefaultPagination
from parents.models import Parent, Passport
from parents.permissions import ParentPermissions, ParentPassportPermissions
from parents.serializers import ParentSerializer, PassportSerializer


class ParentsViewSet(viewsets.ModelViewSet):
    serializer_class = ParentSerializer

    permission_classes = (ParentPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', 'user__id', 'created_at', 'updated_at')
    ordering_fields = ('id', 'user__id', 'created_at', 'updated_at')
    filterset_fields = ['id', 'user', 'created_at', 'updated_at']
    ordering = ('id',)

    def get_queryset(self):
        return Parent.objects.filter(user=self.request.user)


class PassportsViewSet(viewsets.ModelViewSet):
    queryset = Passport.objects
    serializer_class = PassportSerializer

    permission_classes = (ParentPassportPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', 'parent')
    ordering_fields = ('id', 'parent')
    filterset_fields = ['id', 'parent']
    ordering = ('id',)
