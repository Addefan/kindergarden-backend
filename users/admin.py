from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group
from rest_framework.authtoken.models import TokenProxy

from children.models import Child
from parents.models import Parent
from users.models import BaseUser, RegistrationCode


class ChildInline(admin.TabularInline):
    model = Child
    extra = 0
    fields = ('first_name', 'last_name', 'patronymic')
    show_change_link = True

    def has_add_permission(self, request, obj):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class ParentInline(admin.TabularInline):
    model = Parent
    extra = 0
    fields = ('first_name', 'last_name', 'patronymic')
    show_change_link = True

    def has_add_permission(self, request, obj):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class UserModelAdmin(UserAdmin):
    fieldsets = None
    list_display_links = ('id', 'email', 'first_name', 'last_name')
    fields = ('email', 'last_name', 'first_name', 'patronymic', 'role', 'position', 'password', 'is_email_confirmed')
    list_display = ('id', 'email', 'last_name', 'first_name', 'patronymic', 'role', 'position')
    inlines = [ChildInline, ParentInline]
    list_filter = ('role',)
    search_fields = ('first_name', 'last_name', 'patronymic', 'email', 'position', 'role')


@admin.register(RegistrationCode)
class RegistrationCodeAdmin(admin.ModelAdmin):
    pass


admin.site.unregister(Group)
admin.site.unregister(TokenProxy)
admin.site.register(BaseUser, UserModelAdmin)
