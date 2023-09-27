from datetime import datetime, timedelta

from kindergarten.models import Menu, GroupVisit
from kindergarten.services import is_date
from staff.models import Event


def get_queryset_for_report(start_date: str, end_date: str) -> list:
    if not is_date(start_date, "%Y-%m-%d") or not is_date(end_date, "%Y-%m-%d"):
        return []
    start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
    end_date = datetime.strptime(end_date, "%Y-%m-%d").date()

    menu = Menu.objects.prefetch_related("dishes").filter(date__gte=start_date, date__lte=end_date)
    events = Event.objects.filter(started_at__gte=start_date, started_at__lte=end_date + timedelta(days=1))
    visits_count = GroupVisit.objects.filter(status="П", date__gte=start_date, date__lte=end_date)
    missing_count = GroupVisit.objects.filter(status="Н", date__gte=start_date, date__lte=end_date)

    queryset = []
    temp_date = start_date
    while temp_date <= end_date:
        visits_count_per_day = list(filter(lambda x: x.date == temp_date, visits_count))
        missing_count_per_day = list(filter(lambda x: x.date == temp_date, missing_count))
        menu_per_day = list(filter(lambda x: x.date == temp_date, menu))
        events_per_day = list(filter(lambda x: x.started_at.date() == temp_date, events))
        queryset.append(
            {
                "date": temp_date,
                "visits_count": len(visits_count_per_day),
                "missing_count": len(missing_count_per_day),
                "menu": menu_per_day,
                "events": events_per_day
            }
        )
        temp_date += timedelta(days=1)
    return queryset
