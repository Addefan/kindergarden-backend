from datetime import datetime, timedelta

import pytz
from datetimerange import DateTimeRange

START_TIME_HOUR = 8
END_TIME_HOUR = 18
DINNER_START_HOUR = 12
DINNER_END_HOUR = 14
CONSULTATION_MINUTES = 30
MOSCOW_TZ = pytz.timezone("Europe/Moscow")


def get_date_with_offset_hours(date: datetime.date, hours: int) -> datetime:
    datetime_obj = datetime.strptime(date.__str__(), "%Y-%m-%d")
    return datetime_obj + timedelta(hours=hours)


def check_intersection(new_range: DateTimeRange, existing_ranges: list[DateTimeRange]) -> bool:
    for existing_range in existing_ranges:
        if existing_range.is_intersection(new_range):
            return True
    return False


def create_daily_appointment_times(work_range: DateTimeRange, consultation_ranges: list[DateTimeRange]) -> list:
    appointment_times = []
    consultation_time = timedelta(minutes=CONSULTATION_MINUTES)

    for half_hour in work_range.range(consultation_time):
        half_hour_utc = half_hour.astimezone(pytz.utc)
        half_hour_range = DateTimeRange(half_hour_utc, half_hour_utc + consultation_time)

        is_intersecting = check_intersection(half_hour_range, consultation_ranges)

        if not is_intersecting:
            appointment_times.append(
                f"{half_hour_range.start_datetime.astimezone(MOSCOW_TZ)} - "
                f"{half_hour_range.end_datetime.astimezone(MOSCOW_TZ)}"
            )

    return appointment_times


def get_specialist_available_times(consultations):
    available_times = []
    consultations = consultations.all()
    consultations_ranges = [DateTimeRange(cons.start_time, cons.end_time) for cons in consultations]

    week_range = DateTimeRange(start_datetime=datetime.today() + timedelta(days=1),
                               end_datetime=datetime.today() + timedelta(days=7))
    for day in week_range.range(timedelta(days=1)):
        if day.weekday() < 5:
            date = day.date()

            before_dinner = DateTimeRange(get_date_with_offset_hours(date, START_TIME_HOUR),
                                          get_date_with_offset_hours(date, DINNER_START_HOUR))
            after_dinner = DateTimeRange(get_date_with_offset_hours(date, DINNER_END_HOUR),
                                         get_date_with_offset_hours(date, END_TIME_HOUR))

            before_dinner_available_times = create_daily_appointment_times(before_dinner, consultations_ranges)
            after_dinner_available_times = create_daily_appointment_times(after_dinner, consultations_ranges)

            available_times.extend(before_dinner_available_times)
            available_times.extend(after_dinner_available_times)

    return available_times
