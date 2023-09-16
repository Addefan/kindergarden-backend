from django.urls import include, path
from rest_framework.routers import DefaultRouter

from staff.views import PedagogicalCertificationViewSet
from users import views

router = DefaultRouter(trailing_slash=True)

router.register('auth', views.AuthViewSet, basename='auth')
router.register('pedagogical_certifications', PedagogicalCertificationViewSet,
                basename='pedagogical_certifications')

urlpatterns = [
    path('', include(router.urls)),
    path('profile/', views.ProfileAPIView.as_view()),
    path('profile/specialist/', views.ProfileSpecialistAPIView.as_view()),
    path('profile/specialist/timetable/', views.SpecialistTimetableAPIView.as_view({'get': 'list'})),
    path('profile/specialist/timetable/export/', views.SpecialistTimetableExportExcelAPIView.as_view({'get': 'list'})),
    path('unienv_auth_start/', views.get_authorization_start_url, name='unienv_auth_start'),
    path('unienv_auth_callback/', views.oauth_callback, name='oauth_callback'),
]
