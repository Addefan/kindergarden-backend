from django.urls import include, path
from rest_framework.routers import DefaultRouter

from children import views

router = DefaultRouter(trailing_slash=True)

router.register('children/anamnesis', views.AnamnesisViewSet, basename='anamnesis')
router.register('children/birthCertificate', views.BirthCertificateViewSet, basename='birth-certificate')
router.register('children/medicalData', views.MedicalDataViewSet, basename='medical-data',)
router.register('children/application', views.ApplicationViewSet, basename='application')
router.register('children', views.ChildViewSet, basename='children')


urlpatterns = [
    path('', include(router.urls)),
]
