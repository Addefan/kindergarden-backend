from django.contrib.admin import AdminSite


class OverrideAdminSite(AdminSite):
    site_header = 'Детский сад КФУ'
    site_title = 'Детский сад КФУ'

