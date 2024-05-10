from django.http import Http404
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg.utils import swagger_auto_schema
from rest_framework import viewsets, mixins
from rest_framework.authentication import TokenAuthentication
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response

from core.defaults.pagination import DefaultPagination
from parents.models import Parent, Passport
from parents.permissions import ParentPermissions, ParentPassportPermissions
from parents.serializers import ParentSerializer, PassportSerializer


class ParentsViewSet(viewsets.GenericViewSet, mixins.ListModelMixin, mixins.DestroyModelMixin):
    queryset = Parent.objects
    serializer_class = ParentSerializer

    permission_classes = (ParentPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ("=id", "created_at", "updated_at", "first_name", "last_name", "patronymic")
    ordering_fields = ("id", "created_at", "updated_at", "first_name", "last_name", "patronymic")
    filterset_fields = ["id", "user", "created_at", "updated_at", "first_name", "last_name", "patronymic"]
    ordering = ("id",)

    def get_queryset(self):
        if self.request.user.role == "parent":
            parents = Parent.objects.filter(user=self.request.user)
            if len(parents) >= 2:
                return parents

            roles = Parent.Role
            roles = (roles.MOTHER, roles.FATHER)
            curr_role = abs(roles.index(parents.first().role) - 1)

            new_parent = Parent.objects.create(
                user=self.request.user,
                role=roles[curr_role],
                phone=None,
                first_name="",
                last_name="",
                patronymic="",
                work_company="",
                work_position="",
                address_official="",
                address_real="",
                is_confirmed=True,
            )
            serializer = self.get_serializer(new_parent, dict())
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Parent.objects.filter(user=self.request.user)
        else:
            return Parent.objects.all()

    @swagger_auto_schema(
        method="PUT",
        request_body=ParentSerializer,
        tags=["parents"],
        operation_description="Create or update parent",
        operation_summary="Parent create/update",
    )
    @action(
        methods=["PUT"],
        detail=False,
        url_path=r"(?P<role>[^./]+)",
        url_name="put",
    )
    def create_or_update(self, *args, **kwargs):
        role = kwargs["role"]
        if role not in Parent.Role:
            raise Http404()

        try:
            instance = Parent.objects.get(user=self.request.user, role=role)
            serializer = self.get_serializer(instance, data=self.request.data, partial=True)
        except Parent.DoesNotExist:
            serializer = self.get_serializer(data=self.request.data)

        serializer.context.update({"role": role})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data)


class PassportsViewSet(viewsets.ModelViewSet):
    serializer_class = PassportSerializer

    permission_classes = (ParentPassportPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ("=id", "parent")
    ordering_fields = ("id", "parent")
    filterset_fields = ["id", "parent"]
    ordering = ("id",)

    def get_queryset(self):
        return Passport.objects.filter(parent__user=self.request.user)
