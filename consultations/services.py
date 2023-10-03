from datetime import datetime, timedelta

import pytz
from datetimerange import DateTimeRange

START_TIME = 8
END_TIME = 18
DINNER_START = 12
DINNER_END = 14


def get_date_with_offset(date, hours):
    datetime_obj = datetime.strptime(date.__str__(), "%Y-%m-%d")
    return datetime_obj + timedelta(hours=hours)


def get_specialists_available_times(queryset):
    for specialist in queryset:
        consultations = specialist.consultations.all()
        consultations_ranges = [DateTimeRange(cons.start_time, cons.end_time) for cons in consultations]
        week_range = DateTimeRange(start_datetime=datetime.today() + timedelta(days=1),
                                   end_datetime=datetime.today() + timedelta(days=7))
        for day in week_range.range(timedelta(days=1)):
            day_available_times = []
            if day.weekday() < 5:
                date = day.date()

                first_part = DateTimeRange(get_date_with_offset(date, START_TIME),
                                           get_date_with_offset(date, DINNER_START))
                second_part = DateTimeRange(get_date_with_offset(date, DINNER_END),
                                            get_date_with_offset(date, END_TIME))

                for half_hour in first_part.range(timedelta(minutes=30)):
                    half_hour = half_hour.astimezone(pytz.utc)
                    for cr in consultations_ranges:
                        print(half_hour, cr)
                        if half_hour in cr:
                            print(123456)
                            break
        break
