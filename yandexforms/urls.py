from django.urls import path

from yandexforms import views

urlpatterns = [
    path('webhook/', views.log_request),
]
