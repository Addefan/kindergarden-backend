from parents.models import Parent


def create_new_parent(
        user,
        role=Parent.Role.MOTHER,
        phone=None,
        first_name: str = "",
        last_name: str = "",
        patronymic: str = "",
        work_company: str = "",
        work_position: str = "",
        address_official: str = "",
        address_real: str = "",
        is_confirmed: bool = False,
):
    new_parent = Parent()
    new_parent.user = user
    new_parent.role = role
    new_parent.is_confirmed = is_confirmed
    new_parent.first_name = first_name
    new_parent.last_name = last_name
    new_parent.patronymic = patronymic
    new_parent.work_company = work_company
    new_parent.work_position = work_position
    new_parent.phone = phone
    new_parent.address_official = address_official
    new_parent.address_real = address_real

    return new_parent
