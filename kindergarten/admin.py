from django.contrib import admin
from kindergarten import models


@admin.register(models.VBMAPP, models.VbmappFirstLevel, models.VbmappSecondLevel, models.VbmappThirdLevel, models.Group)
class VbmappAdmin(admin.ModelAdmin):
    pass
