from staff.models import Specialist
from users.enums import BaseUserRole
from users.models import BaseUser


def check_specialist(user: BaseUser) -> Specialist | None:
    if user.role == BaseUserRole.SPECIALIST:
        specialist = Specialist.objects.get(user=user)
        return specialist
