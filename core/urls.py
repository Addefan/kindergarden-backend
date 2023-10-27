"""core URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
import object_tools
from django.conf.urls.static import static
from django.contrib import admin
from django.shortcuts import redirect
from django.urls import path, include, re_path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions
# from celery_yandex_serverless.django import worker_view_factory

from core import settings, views
from core.views import auth_admin, timer_worker_view
from core.celery import app

schema_view = get_schema_view(
    openapi.Info(
        title="KPFU Kindergarten API",
        default_version='v1',
        description="API of KPFU kindergarten.",
        terms_of_service="https://www.google.com/policies/terms/",
        contact=openapi.Contact(email="kuz.damir.01@gmail.com"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

api_v1_urls = [
    path('', include('users.urls')),
    path('', include('kindergarten.urls')),
    path('', include('parents.urls')),
    path('', include('children.urls')),
    path('', include('staff.urls')),
    path('status/', views.StatusView.as_view()),
    path('', include('surveys.urls')),
    path('', include('consultations.urls')),
]

urlpatterns = [
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    re_path(r'^swagger/$', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    re_path(r'^redoc/$', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path('admin/autologin/', auth_admin, name='admin-autologin'),
    path('admin/', admin.site.urls),
    path('api/v1/', include(api_v1_urls)),
    path('object-tools/', object_tools.tools.urls),
    path('', lambda request: redirect('admin:index')),
    # path("api/v1/worker/<str:key>/", worker_view_factory(app)),
    path("api/v1/timer_worker/<str:key>/", timer_worker_view),
    path("testing_system/", include('testing_system.urls')),
    path("consultations/", include('consultations.urls'))
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
if settings.DEBUG == True:
    def trigger_error(request):
        division_by_zero = 1 / 0


    urlpatterns += [
        path('sentry-debug/', trigger_error),
        # ...
    ]
