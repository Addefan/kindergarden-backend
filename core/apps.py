from django.contrib.admin.apps import AdminConfig


class OverrideAdminConfig(AdminConfig):
    default_site = "core.admin.OverrideAdminSite"
