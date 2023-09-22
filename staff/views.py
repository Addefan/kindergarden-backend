from django.db.models import Count, Prefetch
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.authentication import TokenAuthentication
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from core.defaults.pagination import DefaultPagination
from core.defaults.permissions import IsSpecialist, IsSuperuser
from kindergarten.models import Group
from staff.filters import FeedbackFilterSet
from staff.models import Feedback, PedagogicalCertification, Event, Specialist
from staff.permissions import FeedbackPermissions
from staff.serializers import FeedbackCreateSerializer, FeedbackViewSerializer, PedagogicalCertificationSerializer, \
    EventSerializer, PedagogicalCertificationStatsSerializer, SpecialistBaseInfoSerializer


class SpecialistViewSet(viewsets.ModelViewSet):
    serializer_class = SpecialistBaseInfoSerializer
    http_method_names = ("get",)
    permission_classes = (IsSuperuser,)

    def get_queryset(self):
        q = Specialist.objects.select_related("user")\
            .prefetch_related(Prefetch("group_set", queryset=Group.objects.only("name")))\
            .prefetch_related(Prefetch(
                "pedagogical_certifications", queryset=PedagogicalCertification.objects.only("year")
            )).all()
        return q


class FeedBackViewSet(viewsets.ModelViewSet):
    serializer_class = FeedbackCreateSerializer

    permission_classes = (IsAuthenticated, FeedbackPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('id',)
    ordering_fields = ('id', 'author', 'child')
    filterset_class = FeedbackFilterSet
    ordering = ('id', 'author', 'child')

    def get_queryset(self):
        if self.request.user.role in ['specialist', 'superuser']:
            return Feedback.objects

        elif self.request.user.role == 'parent':
            return Feedback.objects.filter(is_internal=False).all()

    def list(self, request, *args, **kwargs):
        self.serializer_class = FeedbackViewSerializer
        queryset = self.get_queryset()
        queryset = self.filter_queryset(queryset)

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        self.serializer_class = FeedbackViewSerializer
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class PedagogicalCertificationViewSet(viewsets.ModelViewSet):
    serializer_class = PedagogicalCertificationSerializer
    model = PedagogicalCertification
    permission_classes = (IsSpecialist,)

    def get_queryset(self):
        return self.model.objects.filter(specialist=self.request.user.specialist)


class PedagogicalCertificationStatsView(GenericAPIView):
    permission_classes = (IsSuperuser,)
    serializer_class = PedagogicalCertificationStatsSerializer

    def get(self, request, *args, **kwargs):
        queryset = PedagogicalCertification.objects.values("category").annotate(quantity=Count("id"))
        serializers = PedagogicalCertificationStatsSerializer(queryset, many=True)

        return Response(serializers.data)


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer
    pagination_class = DefaultPagination

    permission_classes = [IsSpecialist]

    def get_queryset(self):
        if self.action == "list" or self.action == "retrieve":
            return Event.objects.all()
        specialist = Specialist.objects.get(user=self.request.user)
        return Event.objects.filter(specialist_id=specialist.id)
