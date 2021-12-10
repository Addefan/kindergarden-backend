from django.shortcuts import render

# Create your views here.
from rest_framework import viewsets
from rest_framework.authentication import TokenAuthentication
from rest_framework.filters import OrderingFilter, SearchFilter

from children.models import Child
from children.permissions import ChildPermissions
from children.serializers import ChildSerializer
from core.defaults.pagination import DefaultPagination


class ChildViewSet(viewsets.ModelViewSet):
    queryset = Child.objects
    serializer_class = ChildSerializer

    permission_classes = (ChildPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', 'first_name', 'last_name', 'patronymic',)
    ordering_fields = ('id', 'user', 'group', 'first_name', 'last_name', 'patronymic')
    filterset_fields = ['id', 'user', 'group', ]
    ordering = ('id',)
