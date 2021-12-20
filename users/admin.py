from django.contrib import admin

# Register your models here.
from users.models import BaseUser, RegistrationCode


@admin.register(BaseUser)
class UserAdmin(admin.ModelAdmin):
    exclude = ('password', 'last_login', 'groups', 'user_permissions', 'date_joined')
    list_display = ('last_name', 'first_name', 'patronymic', 'role',)


@admin.register(RegistrationCode)
class RegistrationCodeAdmin(admin.ModelAdmin):
    pass
