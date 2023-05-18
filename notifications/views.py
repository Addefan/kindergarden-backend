from rest_framework import viewsets, mixins
from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import views

from notifications.models import Notification
from notifications.serializers import NotificationSerializer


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
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet
):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [AllowAny]

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        user_id = kwargs.get('user_id')
        is_read = bool(int(request.GET['is_read']))
        queryset = queryset.filter(user_id=user_id, is_read=is_read)
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data[::-1])

    def partial_update(self, request, *args, **kwargs):
        kwargs['partial'] = True
        request.data['is_read'] = bool(int(request.data['is_read']))
        return self.update(request, *args, **kwargs)
