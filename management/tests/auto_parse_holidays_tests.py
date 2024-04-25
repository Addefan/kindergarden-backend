from unittest.mock import patch

from management.models import Holiday


def test_auto_parse_holidays_with_api_success():
    with patch("management.models.requests.get") as mock_get:
        mock_get.return_value.json.return_value = {
            "year": 2023,
            "months": [
                {"month": 1, "days": "1,2,3,4,5+"},
                {"month": 2, "days": "6,7,8,9,10*"},
            ],
        }

        result = Holiday.auto_parse_holidays()
        assert result is True

        holidays_january = Holiday.objects.filter(date__month=1)
        holidays_february = Holiday.objects.filter(date__month=2)

        assert holidays_january.count() == 5
        assert holidays_february.count() == 4

        for holiday in holidays_january:
            assert holiday.description in ["Праздничный день", "Суббота", "Воскресенье"]

        for holiday in holidays_february:
            assert holiday.description in ["Праздничный день", "Суббота", "Воскресенье"]


def test_auto_parse_holidays_with_api_error():
    with patch("management.models.requests.get") as mock_get:
        mock_get.side_effect = Exception("API is down")

        result = Holiday.auto_parse_holidays()

        assert result is False
        assert Holiday.objects.count() == 0
