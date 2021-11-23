from django.db import models

# Create your models here.


class Group(models.Model):
    #  to be extended
    logo = models.ImageField(upload_to="kindergarten/group_logos")
    name = models.CharField(max_length=255)
    created_at = models.DateField()
    graduated_at = models.DateField()


class GroupVisit(models.Model):
    child = models.ForeignKey("children.Child", on_delete=models.CASCADE)
    group = models.ForeignKey("Group", on_delete=models.CASCADE)
    date = models.DateField()
    status = models.CharField(max_length=10)


class Course(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    specialist = models.ForeignKey("staff.Specialist", on_delete=models.CASCADE)
    start_date = models.DateField()
    finish_date = models.DateField()
