from datetime import datetime, timedelta

import pytest
from datetimerange import DateTimeRange

from consultations.enums import SignupType
from consultations.models import Consultation
from consultations.services import MOSCOW_TZ, check_intersection


def test_intersection_checking(specialist):
    first_cons_start = (datetime.now() + timedelta(days=1)).replace(hour=5)
    first_cons_end = first_cons_start + timedelta(minutes=30)
    Consultation.objects.create(
        full_name="Full Name",
        phone_number="7(999)9999999",
        email="example@example.com",
        child_age=3,
        specialist=specialist,
        type=SignupType.consultation,
        start_time=first_cons_start.astimezone(MOSCOW_TZ),
        end_time=first_cons_end.astimezone(MOSCOW_TZ)
    )

    consultations = Consultation.objects.filter(specialist=specialist).all()
    consultations_ranges = [DateTimeRange(cons.start_time, cons.end_time) for cons in consultations]

    end_intersecting_start = first_cons_end - timedelta(minutes=5)
    end_intersecting_end = end_intersecting_start + timedelta(minutes=30)
    is_intersecting = check_intersection(
        new_range=DateTimeRange(end_intersecting_start.astimezone(MOSCOW_TZ), end_intersecting_end.astimezone(MOSCOW_TZ)),
        existing_ranges=consultations_ranges
    )

    assert is_intersecting is True
