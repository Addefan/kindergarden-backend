from django.urls import path, include
from rest_framework.routers import DefaultRouter

from yandexforms import views

router = DefaultRouter()
router.register('questions', views.FormViewSet, 'questions')
router.register('answers', views.AnswerViewSet, 'answers')

urlpatterns = [
    path('webhook/', views.log_request),
    path('', include(router.urls))
]