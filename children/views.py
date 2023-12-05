import datetime

from django.db.models import Prefetch
from django.http import Http404
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import viewsets, mixins, views, status
from rest_framework.authentication import TokenAuthentication, SessionAuthentication
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response

from children.models import Child, Anamnesis, BirthCertificate, MedicalData, Application
from children.permissions import ChildInfoPermissions, ApplicationPermissions, ChildPermissions
from children.serializers import (
    ChildSerializer,
    AnamnesisSerializer,
    BirthCertificateSerializer,
    MedicalDataSerializer,
    ApplicationSerializer,
    ChildRetrieveSerializer,
    SearchSerializer,
    ChildCountSerializer,
)
from core.defaults.pagination import DefaultPagination
from core.defaults.permissions import IsSpecialist
from core.serializers import ExceptionSerializer
from kindergarten.models import GroupVisit
from management.models import Holiday
from staff.models import Specialist
from users.enums import BaseUserRole


class ChildViewSet(viewsets.ModelViewSet):
    serializer_class = ChildSerializer

    permission_classes = (ChildPermissions,)
    authentication_classes = (TokenAuthentication, SessionAuthentication)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = (
        "=id",
        "first_name",
        "last_name",
        "patronymic",
    )
    ordering_fields = ("id", "user", "group", "first_name", "last_name", "patronymic")
    filterset_fields = ["id", "user", "group", "first_name", "last_name", "patronymic"]
    ordering = ("id",)

    def get_queryset(self):
        if self.request.user.role == BaseUserRole.SPECIALIST:
            specialist = Specialist.objects.get(user=self.request.user)
            return Child.objects.filter(group__in=specialist.group_set.all())
        return Child.objects

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @swagger_auto_schema(
        operation_description="Count visits",
        responses={
            200: openapi.Response("Successful response", ChildRetrieveSerializer),
            400: openapi.Response("Bad request response", ExceptionSerializer),
        },
    )
    def retrieve(self, request, *args, **kwargs):
        instance: Child = self.get_object()
        serializer: ChildSerializer = self.get_serializer(instance)

        # if group is None, this will return all zeros
        data = {
            "group_visits": 0,
            "group_truancies": instance.group_visits.count(),  # as far as visits only cover truancies
            "individual_visits": 0,
            "individual_truancies": instance.individualvisit_set.count(),
        }

        if instance.group is not None:
            last_date = min(datetime.date.today(), instance.group.graduated_at)
            data["group_visits"] = (
                last_date
                - instance.group.created_at
                - datetime.timedelta(days=data["group_truancies"])
                - datetime.timedelta(
                    days=Holiday.objects.filter(date__gte=instance.group.created_at, date__lte=last_date).count()
                )
            ).days
            data["individual_visits"] = (
                last_date
                - instance.group.created_at
                - datetime.timedelta(days=data["individual_truancies"])
                - datetime.timedelta(
                    days=Holiday.objects.filter(date__gte=instance.group.created_at, date__lte=last_date).count()
                )
            ).days
        data.update(serializer.data)
        return Response(data)

    @swagger_auto_schema(
        method="PUT",
        request_body=AnamnesisSerializer,
        tags=["children"],
        operation_description="Create or update anamnesis",
        operation_summary="Anamnesis create/update",
    )
    @action(
        methods=["PUT", "GET"],
        detail=True,
        url_path=r"anamnesis",
        url_name="anamnesis",
        serializer_class=AnamnesisSerializer,
        permission_classes=(ChildInfoPermissions,),
    )
    def anamnesis(self, request, pk=None):
        if request.method == "GET":
            try:
                instance = Anamnesis.objects.get(child=self.get_object())
            except Anamnesis.DoesNotExist as e:
                raise Http404()
            serializer = self.get_serializer(instance)

            return Response(serializer.data)
        else:
            try:
                instance = Anamnesis.objects.get(child=self.get_object())
                serializer = self.get_serializer(instance, request.data, partial=True)
            except Anamnesis.DoesNotExist as e:
                data = request.data
                data.update({"child": self.get_object().id})
                serializer = self.get_serializer(data=data)

            serializer.is_valid(raise_exception=True)
            serializer.save()

            return Response(serializer.data)

    @swagger_auto_schema(
        method="PUT",
        request_body=BirthCertificateSerializer,
        tags=["children"],
        operation_description="Create or update birth certificate",
        operation_summary="Birth certificate create/update",
    )
    @action(
        methods=["GET", "PUT"],
        detail=True,
        url_path=r"birthCertificate",
        url_name="birth-certificate",
        serializer_class=BirthCertificateSerializer,
        permission_classes=(ChildInfoPermissions,),
    )
    def birth_certificate(self, request, pk=None):
        if request.method == "GET":
            try:
                instance = BirthCertificate.objects.get(child=self.get_object())
            except BirthCertificate.DoesNotExist as e:
                raise Http404()
            serializer = BirthCertificateSerializer(instance)
            return Response(serializer.data)
        else:
            try:
                instance = BirthCertificate.objects.get(child=self.get_object())
                serializer = self.get_serializer(instance, request.data, partial=True)
            except BirthCertificate.DoesNotExist as e:
                data = request.data
                data.update({"child": self.get_object().id})
                serializer = self.get_serializer(data=data)

            serializer.is_valid(raise_exception=True)
            serializer.save()

            return Response(serializer.data)

    @swagger_auto_schema(
        method="PUT",
        request_body=MedicalDataSerializer,
        tags=["children"],
        operation_description="Create or update medical data",
        operation_summary="Medical data create/update",
    )
    @action(
        methods=["GET", "PUT"],
        detail=True,
        url_path=r"medicalData",
        url_name="medical-data",
        serializer_class=MedicalDataSerializer,
        permission_classes=(ChildInfoPermissions,),
    )
    def medical_data(self, request, pk=None):
        if request.method == "GET":
            try:
                instance = MedicalData.objects.get(child=self.get_object())
            except MedicalData.DoesNotExist as e:
                raise Http404()
            serializer = MedicalDataSerializer(instance)
            return Response(serializer.data)

        else:
            try:
                instance = MedicalData.objects.get(child=self.get_object())
                serializer = self.get_serializer(instance, request.data, partial=True)
            except MedicalData.DoesNotExist as e:
                data = request.data
                data.update({"child": self.get_object().id})
                serializer = self.get_serializer(data=data)

            serializer.is_valid(raise_exception=True)
            serializer.save()

            return Response(serializer.data)


class ApplicationViewSet(viewsets.ModelViewSet):
    queryset = Application.objects
    serializer_class = ApplicationSerializer

    permission_classes = (ApplicationPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = (
        "=id",
        "=child",
    )
    ordering_fields = ("id", "child", "approved")
    filterset_fields = (
        "id",
        "child",
    )
    ordering = ("id",)


class ChildSearchView(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Child.objects
    serializer_class = SearchSerializer

    permission_classes = (ChildPermissions,)
    authentication_classes = (TokenAuthentication, SessionAuthentication)

    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ("=id", "first_name", "last_name", "patronymic")
    ordering_fields = ("id", "user", "group", "first_name", "last_name", "patronymic")
    filterset_fields = ["id", "user", "group", "first_name", "last_name", "patronymic"]
    ordering = ("id",)

    @swagger_auto_schema(
        operation_description="Search children",
        responses={
            200: openapi.Response("Successful response", SearchSerializer),
            400: openapi.Response("Bad request response", ExceptionSerializer),
        },
    )
    def list(self, request, *args, **kwargs):
        date_filters = dict((filter(lambda s: s[0].startswith("date"), request.query_params.items())))
        holidays = Holiday.objects.filter(**date_filters)
        group_visits = GroupVisit.objects.filter(**date_filters)

        queryset = self.filter_queryset(self.get_queryset())
        queryset = (
            queryset.select_related("group")
            .select_related("user")
            .prefetch_related(Prefetch("group_visits", queryset=group_visits))
        )

        page = self.paginate_queryset(queryset)
        if page is not None:
            page = {
                "holidays": holidays,
                "children": page,
            }
            serializer = self.get_serializer(page)
            return self.get_paginated_response(serializer.data)

        queryset = {
            "holidays": holidays,
            "children": queryset,
        }
        serializer = self.get_serializer(queryset)
        return Response(serializer.data)


class CountChildView(views.APIView):
    permission_classes = [IsSpecialist]

    @swagger_auto_schema(
        operation_description="Get child count in kindergarten",
        responses={
            200: openapi.Response("Successful response", ChildCountSerializer),
            401: openapi.Response("Invalid credentials response"),
            403: openapi.Response("Access denied, not specialist"),
        },
    )
    def get(self, request, *args, **kwargs):
        count_child = Child.objects.count()
        return Response(ChildCountSerializer({"children_count": count_child}).data, status=status.HTTP_200_OK)
