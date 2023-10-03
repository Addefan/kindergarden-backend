from datetime import datetime, timedelta

import pytz
from datetimerange import DateTimeRange

START_TIME = 8
END_TIME = 18
DINNER_START = 12
DINNER_END = 14


def get_date_with_offset_hours(date: datetime.date, hours: int) -> datetime:
    datetime_obj = datetime.strptime(date.__str__(), "%Y-%m-%d")
    return datetime_obj + timedelta(hours=hours)


def create_daily_appointment_times(work_range: DateTimeRange, booked_ranges: list[DateTimeRange]) -> list:
    appointment_times = []

    for half_hour in work_range.range(timedelta(minutes=30)):
        half_hour_range = DateTimeRange(half_hour.astimezone(pytz.utc), half_hour.astimezone(pytz.utc) + timedelta(minutes=30))
        for booked_range in booked_ranges:
            print(booked_range, half_hour_range)
            if booked_range.is_intersection(half_hour_range):
                print(1)
                continue
            appointment_times.append(half_hour)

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

            before_dinner = DateTimeRange(get_date_with_offset_hours(date, START_TIME),
                                          get_date_with_offset_hours(date, DINNER_START))
            after_dinner = DateTimeRange(get_date_with_offset_hours(date, DINNER_END),
                                         get_date_with_offset_hours(date, END_TIME))

            before_dinner_available_times = create_daily_appointment_times(before_dinner, consultations_ranges)
            after_dinner_available_times = create_daily_appointment_times(after_dinner, consultations_ranges)

            available_times.extend(before_dinner_available_times)
            available_times.extend(after_dinner_available_times)

    return available_times
