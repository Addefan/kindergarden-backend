from datetime import timedelta

import pytest
from datetimerange import DateTimeRange

from consultations.fixtures import consultation_times
from consultations.models import Consultation
from consultations.services import MOSCOW_TZ, check_intersection


def test_intersection_checking(consultation_times):
    specialist, consultation_start, consultation_end = consultation_times

    consultations = Consultation.objects.filter(specialist=specialist).all()
    consultations_ranges = [DateTimeRange(cons.start_time, cons.end_time) for cons in consultations]

    intersecting_in_right_start = consultation_end - timedelta(minutes=5)
    intersecting_in_right_end = intersecting_in_right_start + timedelta(minutes=30)
    is_intersecting = check_intersection(
        new_range=DateTimeRange(intersecting_in_right_start.astimezone(MOSCOW_TZ),
                                intersecting_in_right_end.astimezone(MOSCOW_TZ)),
        existing_ranges=consultations_ranges
    )
    assert is_intersecting is True

    intersecting_in_left_end = consultation_start + timedelta(minutes=5)
    intersecting_in_left_start = intersecting_in_left_end - timedelta(minutes=30)
    is_intersecting = check_intersection(
        new_range=DateTimeRange(intersecting_in_left_start.astimezone(MOSCOW_TZ),
                                intersecting_in_left_end.astimezone(MOSCOW_TZ)),
        existing_ranges=consultations_ranges
    )
    assert is_intersecting is True

    intersecting_inside_start = consultation_start + timedelta(minutes=1)
    intersecting_inside_end = consultation_end - timedelta(minutes=1)
    is_intersecting = check_intersection(
        new_range=DateTimeRange(intersecting_inside_start.astimezone(MOSCOW_TZ),
                                intersecting_inside_end.astimezone(MOSCOW_TZ)),
        existing_ranges=consultations_ranges
    )
    assert is_intersecting is True

    not_intersecting_start = consultation_end + timedelta(seconds=1)
    not_intersecting_end = consultation_end + timedelta(minutes=30)
    is_intersecting = check_intersection(
        new_range=DateTimeRange(not_intersecting_start.astimezone(MOSCOW_TZ),
                                not_intersecting_end.astimezone(MOSCOW_TZ)),
        existing_ranges=consultations_ranges
    )
    assert is_intersecting is False
