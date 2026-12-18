"""Tests for boxoffice_api.boxoffice_app.BoxOffice (all HTTP mocked, no network)."""
from datetime import date, timedelta, datetime as dt
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from boxoffice_api.boxoffice_app import BoxOffice
from tests.fixtures import MOJO_TABLE_HTML, NO_TABLE_HTML, OMDB_PAYLOAD, mojo_response


def utc_date(days_ago=0):
    """Today's date in UTC, as the library compares against utcnow()."""
    return dt.utcnow().date() - timedelta(days=days_ago)


@pytest.fixture
def box_office():
    return BoxOffice()


@pytest.fixture
def box_office_df():
    return BoxOffice(outputformat="DF")


def _patch_mojo(html=MOJO_TABLE_HTML):
    """Patch requests.get to return a static Mojo page and capture called URLs."""
    calls = []
    mock = MagicMock(side_effect=lambda url, **kw: (calls.append(url), mojo_response(html))[1])
    return patch("boxoffice_api.boxoffice_app.requests.get", mock), calls


# ----------------------------------------------------------------- check_results
class TestCheckResults:
    def test_finds_table_rows(self, box_office):
        patcher, _ = _patch_mojo()
        with patcher:
            rows = box_office.check_results("https://example.com/")
        assert rows is not None
        assert len(rows) == 4  # header row + 2 data rows + skipped-thin row

    def test_no_table_returns_none(self, box_office):
        patcher, _ = _patch_mojo(html=NO_TABLE_HTML)
        with patcher:
            assert box_office.check_results("https://example.com/") is None

    def test_network_error_returns_none(self, box_office):
        with patch("boxoffice_api.boxoffice_app.requests.get", side_effect=Exception("boom")):
            assert box_office.check_results("https://example.com/") is None


# ----------------------------------------------------------------- _collect_data
class TestCollectData:
    def test_parses_rows_skips_hidden_and_thin(self, box_office):
        patcher, _ = _patch_mojo()
        with patcher:
            data = box_office.get_daily(utc_date().isoformat())
        # "hidden" columns excluded, row with <3 remaining cells skipped
        assert len(data) == 2
        assert "yesterday rank" not in data[0]
        assert data[0]["rank"] == "1"
        assert data[0]["title"] == "Fake Movie One"
        assert data[0]["daily gross"] == "$1,000,000"

    def test_dataframe_output(self, box_office_df):
        patcher, _ = _patch_mojo()
        with patcher:
            df = box_office_df.get_daily(utc_date().isoformat())
        assert isinstance(df, pd.DataFrame)
        assert list(df["title"]) == ["Fake Movie One", "Fake Movie Two"]

    def test_omdb_enrichment_dedupes_per_title(self):
        # table where the same title appears on two rows
        dup_html = MOJO_TABLE_HTML.replace("Fake Movie Two", "Fake Movie One")
        omdb = MagicMock()
        omdb.json.return_value = OMDB_PAYLOAD
        omdb_hits = []

        def fake_get(url, **kw):
            if "omdbapi.com" in url:
                omdb_hits.append(url)
                return omdb
            return mojo_response(html=dup_html)

        with patch("boxoffice_api.boxoffice_app.requests.get", side_effect=fake_get):
            bo = BoxOffice(api_key="FAKEKEY")
            data = bo.get_daily(utc_date().isoformat())
        assert len(data) == 2
        assert data[0]["Director"] == "Fake Director"
        # OMDB called once per unique title, not per row
        assert len(omdb_hits) == 1


# ------------------------------------------------------------------- URL building
class TestEndpoints:
    def _run(self, box_office, method, url_fragment, *args, **kwargs):
        patcher, calls = _patch_mojo()
        with patcher:
            getattr(box_office, method)(*args, **kwargs)
        assert any(url_fragment in u for u in calls), calls

    def test_get_daily_url(self, box_office):
        self._run(box_office, "get_daily", "/date/", utc_date().isoformat())

    def test_get_weekend_url(self, box_office):
        self._run(box_office, "get_weekend", "/weekend/2020W10/", year=2020, week=10)

    def test_get_weekly_url(self, box_office):
        self._run(box_office, "get_weekly", "/weekly/2020W10/", year=2020, week=10)

    def test_get_monthly_url(self, box_office):
        self._run(box_office, "get_monthly", "/month/september/2020/", year=2020, month=9)

    def test_get_season_url(self, box_office):
        self._run(box_office, "get_season", "/season/fall/2020/", year=2020, season="fall")

    def test_get_quarterly_url(self, box_office):
        self._run(box_office, "get_quarterly", "/quarter/q3/2020/", quarterly=3, year=2020)

    def test_get_yearly_url(self, box_office):
        self._run(box_office, "get_yearly", "/year/2020/", year=2020)


# ------------------------------------------------------- invalid input short-circuits
class TestInvalidInputsReturnNone:
    """Invalid input must never reach the network."""

    def _assert_no_request(self, box_office, method, *args, **kwargs):
        with patch("boxoffice_api.boxoffice_app.requests.get") as mock:
            result = getattr(box_office, method)(*args, **kwargs)
        mock.assert_not_called()
        return result

    def test_daily_future(self, box_office):
        future = (utc_date() + timedelta(days=3)).isoformat()
        assert self._assert_no_request(box_office, "get_daily", future) is None

    def test_daily_bad_format(self, box_office):
        assert self._assert_no_request(box_office, "get_daily", "not-a-date") is None

    def test_weekend_bad_year(self, box_office):
        assert self._assert_no_request(box_office, "get_weekend", year=1981, week=10) is None

    def test_weekend_bad_week(self, box_office):
        assert self._assert_no_request(box_office, "get_weekend", year=2020, week=53) is None

    def test_weekly_bad_year(self, box_office):
        assert self._assert_no_request(box_office, "get_weekly", year=1981, week=10) is None

    def test_monthly_bad_month(self, box_office):
        assert self._assert_no_request(box_office, "get_monthly", year=2020, month=13) is None

    def test_season_bad_name(self, box_office):
        assert self._assert_no_request(box_office, "get_season", year=2020, season="rainy") is None

    def test_quarterly_bad_quarter(self, box_office):
        assert self._assert_no_request(box_office, "get_quarterly", quarterly=6, year=2020) is None

    def test_yearly_bad_year(self, box_office):
        assert self._assert_no_request(box_office, "get_yearly", year=1981) is None
