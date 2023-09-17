from django.urls import include, path
from rest_framework.routers import DefaultRouter

from staff import views

router = DefaultRouter(trailing_slash=True)

router.register('feedback', views.FeedBackViewSet, basename='feedback')
router.register('event', views.EventViewSet, basename='events')

urlpatterns = [
    path('', include(router.urls)),
]
