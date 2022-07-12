from django.urls import include, path
from rest_framework.routers import DefaultRouter

from surveys import views

router = DefaultRouter(trailing_slash=True)

urlpatterns = [
    path('', include(router.urls)),
    path('tests/', views.CommonSurveysApiView.as_view()),
    path('children/<int:child_id>/tests/', views.PortraitSurveysApiView.as_view()),
    path('request/', views.TestingSystemApiView.as_view())
]
