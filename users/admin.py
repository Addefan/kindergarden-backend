from django.contrib import admin

# Register your models here.
from users.models import BaseUser


@admin.register(BaseUser)
class UserAdmin(admin.ModelAdmin):
    ...
