from django.conf import settings


def frontend_host(request):
    """Context processor to add FRONTEND_HOST into templates"""
    return {"FRONTEND_HOST": settings.FRONTEND_HOST}
