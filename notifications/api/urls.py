from django.urls import path

from api import views

urlpatterns = [
    path('unread_notifications/<int:user_id>', views.UnreadNotifications.as_view(), name='unread_notifications'),
    path('notifications/<int:user_id>', views.NotificationsViewSet.as_view({'get': 'list'}),
         name='get_notifications'),
    path('notifications/', views.NotificationsViewSet.as_view({'post': 'create'}),
         name='create_notifications'),
    path('notifications/<int:pk>', views.NotificationsViewSet.as_view({'delete': 'destroy'}),
         name='delete_notifications'),
]
