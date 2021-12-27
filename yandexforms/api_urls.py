from django.urls import path, include
from rest_framework.routers import DefaultRouter

from yandexforms import views

router = DefaultRouter()
router.register('forms', views.FormViewSet, 'forms')
router.register('answers', views.AnswerViewSet, 'answers')

urlpatterns = [
    path('', include(router.urls))
]