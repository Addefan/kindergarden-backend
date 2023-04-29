from rest_framework import viewsets, mixins
from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from api.models import Notification
from api.serializers import NotificationSerializer


class UnreadNotifications(RetrieveAPIView):
    def retrieve(self, request, *args, **kwargs):
        user_id = kwargs.get('user_id')
        print(user_id)
        unread_count = Notification.objects.filter(user_id=user_id, is_read=False).count()
        return Response({'user_id': user_id, 'unread_count': unread_count})


class NotificationsViewSet(
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet
):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [AllowAny]

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        user_id = kwargs.get('user_id')
        queryset = queryset.filter(user_id=user_id)
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
