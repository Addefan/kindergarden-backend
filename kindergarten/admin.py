from django.contrib import admin
from kindergarten import models


@admin.register(
    models.VBMAPP,
    models.VbmappFirstLevel,
    models.VbmappSecondLevel,
    models.VbmappThirdLevel,
    models.Group,
    models.Course,
    models.IndividualVisit,
    models.GroupVisit,
)
class VbmappAdmin(admin.ModelAdmin):
    pass
