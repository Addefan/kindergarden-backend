import random
import string
from typing import Iterable

from django.contrib import admin
from django.contrib.admin.models import LogEntry, CHANGE
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group
from django.contrib.contenttypes.models import ContentType
from django.db.models import Case, Count, When, Value, BooleanField
from rest_framework.authtoken.models import TokenProxy
from django.utils.html import format_html

from core.utils.admin_utils import get_model_change
from import_export.admin import ImportExportModelAdmin
from import_export import resources
from children.models import Child
from parents.models import Parent
from users.models import RegistrationCode, BaseUser
from users.tasks import send_mail_password_changed
from django.contrib.auth.hashers import make_password


@admin.action(description="Сгенерировать пароль и отправить на почту")
def generate_password(modeladmin, request, queryset: Iterable[BaseUser]):
    for user in queryset:
        chars = string.ascii_letters + string.digits
        password_sequence = (random.choice(chars) for i in range(10))
        password = "".join(password_sequence)
        user.set_password(password)
        user.save()
        send_mail_password_changed.delay(user.email, password)
        LogEntry.objects.log_action(
            user_id=request.user.id,
            object_id=user.id,
            content_type_id=ContentType.objects.get_for_model(user).id,
            object_repr=f"Администратор {request.user.email} установил новый пароль пользователю {user.email}",
            action_flag=CHANGE,
            change_message="Изменено",
        )


class ChildInline(admin.TabularInline):
    model = Child
    extra = 0
    fields = ("first_name", "last_name", "patronymic")
    show_change_link = True


class ParentInline(admin.TabularInline):
    model = Parent
    extra = 0
    fields = ("first_name", "last_name", "patronymic")
    show_change_link = True


@admin.register(RegistrationCode)
class RegistrationCodeAdmin(admin.ModelAdmin):
    pass


class BaseUserResource(resources.ModelResource):
    def before_import_row(self, row, **kwargs):
        value = str(row["password"])
        row["password"] = make_password(value)

    class Meta:
        model = BaseUser
        fields = ("password", "email", "first_name", "last_name", "is_email_confirmed", "patronymic", "role")

        import_id_fields = ("email",)


@admin.register(BaseUser)
class UserAdmin(UserAdmin, ImportExportModelAdmin):
    fieldsets = None
    list_display_links = ("id", "email", "first_name", "last_name")
    resource_class = BaseUserResource
    list_display = (
        "id",
        "email",
        "last_name",
        "first_name",
        "patronymic",
        "authorized_at_least_ones",
        "display_user",
        "role",
    )
    search_fields = ("first_name", "last_name", "patronymic", "email", "role")
    inlines = [ChildInline, ParentInline]
    list_filter = ("role",)
    actions = [generate_password]

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Личная информация", {"fields": ("username", "first_name", "last_name", "patronymic")}),
        ("Разрешения", {"fields": ("is_email_confirmed", "role")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "password1", "password2", "is_email_confirmed", "role"),
            },
        ),
    )

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return (
            queryset.select_related("auth_token")
            .annotate(token_count=Count("auth_token"))
            .annotate(
                is_token_exists=Case(
                    When(token_count__gt=0, then=Value(True)), default=Value(False), output_field=BooleanField()
                )
            )
        )

    @admin.display(description="Входил ли пользователь в систему", boolean=True)
    def authorized_at_least_ones(self, obj):
        return obj.last_login is not None or obj.is_token_exists

    @admin.display(description="Пользователь")
    def display_user(self, obj: BaseUser):
        if obj is None:
            return "-"
        return format_html(
            '<a href="{}">{} {} {} {}</a>',
            get_model_change(obj),
            obj.last_name,
            obj.first_name,
            obj.patronymic if obj.patronymic else "-",
            obj.email,
        )

    display_user.allow_tags = True


admin.site.unregister(Group)
admin.site.unregister(TokenProxy)
