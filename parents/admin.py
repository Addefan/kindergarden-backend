from django.contrib import admin

from parents.models import Parent, Passport


@admin.register(Parent, Passport)
class ParentAdmin(admin.ModelAdmin):
    ...
