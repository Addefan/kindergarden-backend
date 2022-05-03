from django_filters import OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.authentication import TokenAuthentication
from rest_framework.filters import SearchFilter
from rest_framework.permissions import AllowAny

from core.defaults.pagination import DefaultPagination
from staff.permissions import FeedbackPermissions
from staff.models import Feedback
from staff.serializers import FeedbackCreateSerializer, FeedbackViewSerializer


class FeedBackViewSet(viewsets.ModelViewSet):
    serializer_class = FeedbackCreateSerializer

    permission_classes = (FeedbackPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('id',)
    ordering_fields = ('id', 'author', 'child')
    filterset_fields = ('id', 'author', 'child')
    ordering = ('id', 'specialist', 'child')

    def get_queryset(self):
        if self.request.user.role in ['specialist', 'superuser']:
            return Feedback.objects.all()

        elif self.request.user.role == 'parent':
            return Feedback.objects.filter(is_internal=False)

    def list(self, request, *args, **kwargs):
        self.serializer_class = FeedbackViewSerializer
        super(FeedBackViewSet, self).list(request, *args, **kwargs)

    def retrieve(self, request, *args, **kwargs):
        self.serializer_class = FeedbackViewSerializer
        super(FeedBackViewSet, self).retrieve(request, *args, **kwargs)