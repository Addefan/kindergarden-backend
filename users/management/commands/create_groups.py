from django.contrib.auth.models import Group, Permission
from django.core.management import BaseCommand

from users.enums import BaseUserRole, GROUPS_FORBIDDEN_ACTIONS


class Command(BaseCommand):
    @staticmethod
    def create_and_get_groups():
        roles = BaseUserRole.values
        return Group.objects.bulk_create(map(lambda x: Group(name=x), roles))

    @staticmethod
    def set_permissions(groups):
        for group in groups:
            group.permissions.set(Permission.objects.
                                  exclude(codename__in=GROUPS_FORBIDDEN_ACTIONS
                                          .get(group.name, [])
                                          )
                                  )

    def handle(self, *args, **options):
        groups = self.create_and_get_groups()
        print("Groups were successfully created!")
        self.set_permissions(groups)
        print("Permissions were successfully assigned!")
