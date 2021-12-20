from django.contrib import admin

from children import models


@admin.register(
    models.Child,
    models.Anamnesis,
    models.Application,
    models.MedicalData,
    models.BirthCertificate,
)
class ChildrenAdmin(admin.ModelAdmin):
    pass
