from django.contrib import admin
from django.utils.html import format_html

from core.utils.admin_utils import get_model_change
from parents.models import Parent, Passport


class PassportInline(admin.StackedInline):
    model = Passport
    extra = 0


@admin.register(Parent)
class ParentAdmin(admin.ModelAdmin):
    list_display = ("get_credentials", "is_confirmed", "get_work", "get_children")
    search_fields = ("first_name", "last_name", "patronymic", "work_position", "work_company")
    list_filter = ("is_confirmed",)
    readonly_fields = ("get_children_links",)
    inlines = [
        PassportInline,
    ]

    @admin.display(description="ФИО")
    def get_credentials(self, obj: Parent):
        return f"{obj.last_name} {obj.first_name} {obj.patronymic if obj.patronymic else ''}"

    @admin.display(description="Место работы")
    def get_work(self, obj: Parent):
        return format_html(
            "<p><b>Должность: </b>{} </br> <b>Организация: </b>{}</p>", obj.work_position, obj.work_company
        )

    @admin.display(description="Дети")
    def get_children(self, obj: Parent):
        return format_html(
            "</br>".join(
                [
                    f"{child.first_name} {child.last_name} {child.patronymic if child.patronymic else ''}"
                    for child in (obj.user.child_set.all() if obj.user is not None else [])
                ]
            )
        )

    @admin.display(description="Сслыки на детей")
    def get_children_links(self, obj: Parent):
        return format_html(
            "</br>".join(
                [
                    f"<a href={get_model_change(child)}>{child.first_name} {child.last_name} {child.patronymic if child.patronymic else ''}</a>"
                    for child in obj.user.child_set.all()
                ]
            )
        )
