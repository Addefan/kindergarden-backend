import random
import string
from typing import Iterable

from django.contrib import admin
from django.contrib.admin.models import LogEntry, CHANGE
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group
from django.contrib.contenttypes.models import ContentType
from rest_framework.authtoken.models import TokenProxy

from children.models import Child
from parents.models import Parent
from users.models import BaseUser, RegistrationCode
from users.tasks import send_mail_password_changed


@admin.action(description="Сгенерировать пароль и отправить на почту")
def generate_password(modeladmin, request, queryset: Iterable[BaseUser]):
    for user in queryset:
        chars = string.ascii_letters + string.digits
        password_sequence = (random.choice(chars) for i in range(10))
        password = "".join(password_sequence)
        user.set_password(password)
        user.save()
        send_mail_password_changed.delay(user.email, password)
        print(ContentType.objects.all())
        LogEntry.objects.log_action(user_id=request.user.id,
                                    object_id=user.id,
                                    content_type_id=ContentType.objects.get_for_model(user).id,
                                    object_repr=f"Администратор {request.user.email} установил новый пароль пользователю {user.email}",
                                    action_flag=CHANGE,
                                    change_message='Изменено')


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
    fields = ('email', 'last_name', 'first_name', 'patronymic', 'role', 'password', 'is_email_confirmed')
    list_display = ('id', 'email', 'last_name', 'first_name', 'patronymic', "authorized_at_least_ones",  'role')
    inlines = [ChildInline, ParentInline]
    list_filter = ('role',)
    search_fields = ('first_name', 'last_name', 'patronymic', 'email', 'role')
    actions = [generate_password]

    def authorized_at_least_ones(self, obj: BaseUser):
        return "Входил" if obj.last_login is not None else "Нет"

    authorized_at_least_ones.short_description = "Входил ли пользователь в систему"


@admin.register(RegistrationCode)
class RegistrationCodeAdmin(admin.ModelAdmin):
    pass


admin.site.unregister(Group)
admin.site.unregister(TokenProxy)
admin.site.register(BaseUser, UserModelAdmin)
