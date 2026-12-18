"""Tests for boxoffice_api.validator.Validator (pure logic, no network)."""
from datetime import datetime as dt, date, timedelta

import pytest

from boxoffice_api.validator import Validator


@pytest.fixture
def validator():
    return Validator()


# ---------------------------------------------------------------- check_daily
class TestCheckDaily:
    def test_valid_past_date_sets_result(self, validator):
        d = date.today() - timedelta(days=1)
        validator.check_daily(d.isoformat())
        assert validator.is_valued is True
        assert validator.result == d

    def test_today_is_valid(self, validator):
        validator.check_daily(dt.utcnow().date().isoformat())
        assert validator.is_valued is True

    def test_future_date_rejected(self, validator):
        future = date.today() + timedelta(days=2)
        validator.check_daily(future.isoformat())
        assert validator.is_valued is False
        assert validator.result is None

    def test_bad_format_rejected(self, validator):
        validator.check_daily("09/21/2023")
        assert validator.is_valued is False

    def test_accepts_date_object_via_str(self, validator):
        d = date.today() - timedelta(days=1)
        validator.check_daily(d)
        assert validator.result == d


# --------------------------------------------------------------- check_weekly
class TestCheckWeekly:
    def test_valid_past_year_week(self, validator):
        assert validator.check_weekly(year=2020, week=10) is True
        assert validator.is_valued is True

    def test_week_52_is_valid(self, validator):
        assert validator.check_weekly(year=2020, week=52) is True

    def test_year_before_1982_rejected(self, validator):
        validator.check_weekly(year=1981, week=10)
        assert validator.is_valued is False

    def test_week_above_52_rejected(self, validator):
        validator.check_weekly(year=2020, week=53)
        assert validator.is_valued is False

    def test_future_year_rejected(self, validator):
        validator.check_weekly(year=date.today().year + 1, week=1)
        assert validator.is_valued is False

    def test_future_week_in_current_year_rejected(self, validator):
        current_year, current_week, _ = date.today().isocalendar()
        validator.check_weekly(year=current_year, week=min(current_week + 5, 52))
        assert validator.is_valued is False

    def test_non_integer_week_rejected(self, validator):
        validator.check_weekly(year=2020, week="abc")
        assert validator.is_valued is False


# -------------------------------------------------------------- check_monthly
class TestCheckMonthly:
    @pytest.mark.parametrize("month", range(1, 13))
    def test_valid_months(self, validator, month):
        assert validator.check_monthly(year=2020, month=month) is True

    def test_month_zero_rejected(self, validator):
        validator.check_monthly(year=2020, month=0)
        assert validator.is_valued is False

    def test_month_13_rejected(self, validator):
        validator.check_monthly(year=2020, month=13)
        assert validator.is_valued is False

    def test_year_before_1982_rejected(self, validator):
        validator.check_monthly(year=1981, month=5)
        assert validator.is_valued is False

    def test_future_year_rejected(self, validator):
        validator.check_monthly(year=date.today().year + 1, month=5)
        assert validator.is_valued is False


# ------------------------------------------------------------ check_quarterly
class TestCheckQuarterly:
    @pytest.mark.parametrize("q", [1, 2, 3, 4])
    def test_valid_quarters(self, validator, q):
        assert validator.check_quarterly(q=q, year=2020) is True

    def test_quarter_zero_rejected(self, validator):
        validator.check_quarterly(q=0, year=2020)
        assert validator.is_valued is False

    def test_quarter_five_rejected(self, validator):
        validator.check_quarterly(q=5, year=2020)
        assert validator.is_valued is False

    def test_year_before_1982_rejected(self, validator):
        validator.check_quarterly(q=2, year=1981)
        assert validator.is_valued is False


# --------------------------------------------------------------- validate_year
class TestValidateYear:
    def test_valid_year(self, validator):
        assert validator.validate_year(year=2020) is True

    def test_1982_is_valid(self, validator):
        assert validator.validate_year(year=1982) is True

    def test_year_before_1982_rejected(self, validator):
        validator.validate_year(year=1981)
        assert validator.is_valued is False

    def test_future_year_rejected(self, validator):
        validator.validate_year(year=date.today().year + 1)
        assert validator.is_valued is False


# ------------------------------------------------------------- season_validate
class TestSeasonValidate:
    @pytest.mark.parametrize("season", ["spring", "summer", "fall", "winter"])
    def test_valid_seasons(self, validator, season):
        assert validator.season_validate(year=2020, season=season) is True

    def test_season_case_insensitive(self, validator):
        assert validator.season_validate(year=2020, season="FALL") is True

    def test_invalid_season_raises(self, validator):
        with pytest.raises(ValueError):
            validator.season_validate(year=2020, season="monsoon")


# ------------------------------------------------- simple predicate helpers
class TestHelpers:
    def test_check_integer(self, validator):
        assert validator.check_integer(5) is True
        assert validator.check_integer("5") is False

    def test_check_year(self, validator):
        assert validator.check_year(2020) is True
        assert validator.check_year(1981) is False
        assert validator.check_year("2020") is None

    def test_check_month(self, validator):
        assert validator.check_month(6) is True
        assert validator.check_month(13) is False
        assert validator.check_month("6") is None

    def test_check_week(self, validator):
        assert validator.check_week(20) is True
        assert validator.check_week(53) is False
        assert validator.check_week("20") is None
