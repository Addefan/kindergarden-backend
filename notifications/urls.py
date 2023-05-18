from django.urls import path
from django.contrib import admin
from notifications import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('unread_notifications/<int:user_id>', views.UnreadNotifications.as_view(),
         name='unread_notifications'),
    path('notifications/<int:user_id>', views.NotificationsViewSet.as_view({'get': 'list'}),
         name='get_notifications'),
    path('notifications/', views.NotificationsViewSet.as_view({'post': 'create'}),
         name='create_notifications'),
    path('notifications/delete/<int:pk>', views.NotificationsViewSet.as_view({'delete': 'destroy'}),
         name='delete_notifications'),
    path('notifications/update/<int:pk>', views.NotificationsViewSet.as_view({'put': 'partial_update'}),
         name='update_notifications')
]
