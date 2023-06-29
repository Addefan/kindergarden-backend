from django.contrib.auth.models import Group
from django.db.models.signals import post_save

from users.models import BaseUser


def user_saved_handler(instance, *args, **kwargs):
    instance.groups.clear()
    instance.groups.add(Group.objects.get(name=instance.role))


post_save.connect(user_saved_handler, sender=BaseUser)
