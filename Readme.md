# boxoffice_api

[![CI](https://github.com/Stink-Po/boxoffice_api/actions/workflows/tests.yml/badge.svg)](https://github.com/Stink-Po/boxoffice_api/actions/workflows/tests.yml)
[![Downloads](https://static.pepy.tech/badge/boxoffice_api)](https://pepy.tech/project/boxoffice_api)
[![PyPI](https://img.shields.io/pypi/v/boxoffice_api)](https://pypi.org/project/boxoffice_api/)

Unofficial Python client for [Box Office Mojo](https://www.boxofficemojo.com).
It scrapes the public ranking tables and returns daily, weekend, weekly, monthly,
seasonal, quarterly and yearly box office data as plain dictionaries or as a
pandas DataFrame. With an optional [OMDb](https://www.omdbapi.com/) API key, each
movie row is enriched with poster URL, director, cast and plot.

## Installation

```bash
pip install boxoffice_api
```

## Quick start

```python
from boxoffice_api import BoxOffice

box_office = BoxOffice()               # no OMDb key needed for the ranking tables
daily = box_office.get_daily("2023-09-21")
print(daily[0])
```

```python
{
    'rank': '1',
    'title': 'Fake Movie One',
    'daily gross': '$1,000,000',
    'theaters': '3,000',
    ...
}
```

### Enriched data (optional OMDb key)

```python
box_office = BoxOffice(api_key="your_omdb_key")   # free key: 1,000 requests/day
data = box_office.get_daily("2023-09-21")         # each row now includes
                                                  # Poster, Director, Plot, ...
```

### pandas output

```python
box_office = BoxOffice(outputformat="DF")
df = box_office.get_yearly(2023)   # returns a pandas.DataFrame
```

## API

| Method | Parameters | Returns |
|---|---|---|
| `get_daily(date)` | `date` as `YYYY-MM-DD` (not in the future) | daily chart |
| `get_weekend(year, week)` | year ≥ 1982, week 1–52 | weekend chart |
| `get_weekly(year, week)` | year ≥ 1982, week 1–52 | weekly chart |
| `get_monthly(year, month)` | year ≥ 1982, month 1–12 | monthly chart |
| `get_season(year, season)` | year ≥ 1982, `spring/summer/fall/winter` | seasonal chart |
| `get_quarterly(quarterly, year)` | quarter 1–4, year ≥ 1982 | quarterly chart |
| `get_yearly(year)` | year ≥ 1982 | yearly chart |

Invalid input is rejected before any network request is made.

## Notes

- This is a scraper, not an official API: table layouts on Box Office Mojo may
  change; if a parser test fails, that is usually why.
- OMDb enrichment is cached per movie title within one call, so a chart with
  repeated titles does not repeat API calls.
- Internet access is required at runtime.

## Development

```bash
pip install -r requirements-dev.txt
pip install -e .
pytest tests
```

The test suite is fully offline — HTTP responses are mocked with fixture HTML,
so `pytest` never hits Box Office Mojo or OMDb.

## License

MIT — see [LICENSE.md](LICENSE.md).
