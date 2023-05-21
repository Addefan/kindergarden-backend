from django.urls import include, path
from rest_framework.routers import DefaultRouter

from users import views

router = DefaultRouter(trailing_slash=True)

router.register('auth', views.AuthViewSet, basename='auth')

urlpatterns = [
    path('', include(router.urls)),
    path('profile/', views.ProfileAPIView.as_view(),
         name='profile_info'),
    path('profile/specialist/', views.ProfileSpecialistAPIView.as_view(),
         name='profile_specialist'),
    path('profile/specialist/timetable/', views.SpecialistTimetableAPIView.as_view({'get': 'list'})),
    path('profile/specialist/timetable/export/', views.SpecialistTimetableExportExcelAPIView.as_view({'get': 'list'})),
]
