import datetime

from staff.models import Specialist


def update_specialist_experience(specialist: Specialist):
    if specialist is None:
        return None

    curr_date = datetime.datetime.now().date()
    days_in_year = 365
    specialist.overall_exp_years_count = (curr_date - specialist.overall_exp_date_from).days // days_in_year
    specialist.profile_exp_years_count = (curr_date - specialist.profile_exp_date_from).days // days_in_year
    specialist.uni_exp_years_count = (curr_date - specialist.uni_exp_date_from).days // days_in_year
    specialist.current_position_exp_years_count = (
        curr_date - specialist.current_position_exp_date_from
    ).days // days_in_year
    specialist.current_organization_exp_years_count = (
        curr_date - specialist.current_organization_exp_date_from
    ).days // days_in_year
    specialist.kpfu_exp_years_count = (curr_date - specialist.kpfu_exp_date_from).days // days_in_year
    specialist.science_exp_years_count = (curr_date - specialist.science_exp_date_from).days // days_in_year
    specialist.seniority_years_count = (curr_date - specialist.seniority_date_from).days // days_in_year
    return specialist
