import datetime

from staff.models import Specialist


def update_specialist_experience(specialist: Specialist):
    if specialist is None:
        return None

    curr_date = datetime.datetime.now().date()
    days_in_year = 365

    specialist.overall_exp_years_count = (
        (curr_date - specialist.overall_exp_date_from).days // days_in_year
        if specialist.overall_exp_date_from
        else None
    )
    specialist.profile_exp_years_count = (
        (curr_date - specialist.profile_exp_date_from).days // days_in_year
        if specialist.profile_exp_date_from
        else None
    )
    specialist.uni_exp_years_count = (
        (curr_date - specialist.uni_exp_date_from).days // days_in_year if specialist.uni_exp_date_from else None
    )
    specialist.current_position_exp_years_count = (
        (curr_date - specialist.current_position_exp_date_from).days // days_in_year
        if specialist.current_position_exp_date_from
        else None
    )
    specialist.current_organization_exp_years_count = (
        (curr_date - specialist.current_organization_exp_date_from).days // days_in_year
        if specialist.current_organization_exp_date_from
        else None
    )
    specialist.kpfu_exp_years_count = (
        (curr_date - specialist.kpfu_exp_date_from).days // days_in_year if specialist.kpfu_exp_date_from else None
    )
    specialist.science_exp_years_count = (
        (curr_date - specialist.science_exp_date_from).days // days_in_year
        if specialist.science_exp_date_from
        else None
    )
    specialist.seniority_years_count = (
        (curr_date - specialist.seniority_date_from).days // days_in_year if specialist.seniority_date_from else None
    )
    return specialist
