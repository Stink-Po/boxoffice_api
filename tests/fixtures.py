"""Offline test fixtures: minimal Box Office Mojo HTML tables and OMDb payloads.

Column layout mirrors the real Mojo tables the parser expects: hidden cells are
dropped, and the title must land at visible index 2.
"""
from unittest.mock import MagicMock

MOJO_TABLE_HTML = """
<html><body>
<table class="mojo-body-table">
  <tr>
    <th hidden>total rank</th>
    <th>rank</th>
    <th class="hidden">yesterday rank</th>
    <th>daily gross</th>
    <th>title</th>
    <th>theaters</th>
  </tr>
  <tr>
    <td class="hidden">0</td>
    <td>1</td>
    <td class="hidden">1</td>
    <td>$1,000,000</td>
    <td>Fake Movie One</td>
    <td>3,000</td>
  </tr>
  <tr>
    <td class="hidden">0</td>
    <td>2</td>
    <td class="hidden">1</td>
    <td>$500,000</td>
    <td>Fake Movie Two</td>
    <td>2,000</td>
  </tr>
  <tr>
    <td>only</td>
    <td>two</td>
  </tr>
</table>
</body></html>
"""

NO_TABLE_HTML = "<html><body><p>no data</p></body></html>"

OMDB_PAYLOAD = {
    "Title": "Fake Movie One",
    "Poster": "https://example.com/poster.jpg",
    "Director": "Fake Director",
}


def mojo_response(html=MOJO_TABLE_HTML):
    resp = MagicMock()
    resp.text = html
    return resp
