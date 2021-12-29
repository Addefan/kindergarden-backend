from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.authentication import TokenAuthentication
from rest_framework.filters import OrderingFilter, SearchFilter

from core.defaults.pagination import DefaultPagination
from parents.models import Parent, Passport
from parents.permissions import ParentPermissions, ParentPassportPermissions
from parents.serializers import ParentSerializer, PassportSerializer


class ParentsViewSet(viewsets.ModelViewSet):
    queryset = Parent.objects
    serializer_class = ParentSerializer

    permission_classes = (ParentPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', 'created_at', 'updated_at', 'first_name', 'last_name', 'patronymic')
    ordering_fields = ('id', 'created_at', 'updated_at', 'first_name', 'last_name', 'patronymic')
    filterset_fields = ['id', 'user', 'created_at', 'updated_at', 'first_name', 'last_name', 'patronymic']
    ordering = ('id',)


class PassportsViewSet(viewsets.ModelViewSet):
    serializer_class = PassportSerializer

    permission_classes = (ParentPassportPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', 'parent')
    ordering_fields = ('id', 'parent')
    filterset_fields = ['id', 'parent']
    ordering = ('id',)

    def get_queryset(self):
        return Passport.objects.filter(parent__user=self.request.user)
