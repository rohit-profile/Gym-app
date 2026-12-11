"""Minimal Google Sheets API v4 client using a service account."""
from urllib.parse import quote

from django.conf import settings
from django.core.cache import cache

BASE = "https://sheets.googleapis.com/v4/spreadsheets"
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


def _header_key(tab):
    return "sheet-header:" + tab.replace(" ", "-")


class SheetsError(Exception):
    pass


def column(index):
    name = ""
    while index:
        index, rem = divmod(index - 1, 26)
        name = chr(65 + rem) + name
    return name


class SheetsClient:
    timeout = 20

    def __init__(self):
        from google.auth.transport.requests import AuthorizedSession
        from google.oauth2 import service_account

        try:
            credentials = service_account.Credentials.from_service_account_file(
                settings.GOOGLE_SERVICE_ACCOUNT_FILE, scopes=SCOPES)
        except (OSError, ValueError, KeyError) as exc:
            raise SheetsError(f"Could not read the service account file: {type(exc).__name__}") from exc
        self.session = AuthorizedSession(credentials)
        self.url = f"{BASE}/{quote(settings.GOOGLE_SHEET_ID, safe='')}"

    def _call(self, method, path="", **kwargs):
        try:
            response = self.session.request(method, self.url + path, timeout=self.timeout, **kwargs)
        except Exception as exc:
            raise SheetsError(f"Network or authentication error: {type(exc).__name__}: {exc}") from exc
        if not response.ok:
            try:
                message = response.json()["error"]["message"]
            except (ValueError, KeyError, TypeError):
                message = response.text[:200]
            raise SheetsError(f"Google Sheets HTTP {response.status_code}: {message}")
        return response.json()

    @staticmethod
    def _range(tab, cells):
        return "'" + tab.replace("'", "''") + "'!" + cells

    def info(self):
        data = self._call("GET", params={"fields": "properties.title,sheets.properties(sheetId,title)"})
        return data["properties"]["title"], {s["properties"]["title"]: s["properties"]["sheetId"]
                                             for s in data.get("sheets", [])}

    def ensure_tab(self, tab, headers, existing):
        if tab not in existing:
            reply = self._call("POST", ":batchUpdate", json={"requests": [{"addSheet": {"properties": {
                "title": tab, "gridProperties": {"frozenRowCount": 1}}}}]})
            existing[tab] = reply["replies"][0]["addSheet"]["properties"]["sheetId"]
            cache.delete(_header_key(tab))
        # Re-assert headers once a day rather than on every sync, to stay inside API quotas.
        if not cache.get(_header_key(tab)):
            self.write(tab, {1: headers})
            cache.set(_header_key(tab), 1, 86400)

    def keys(self, tab):
        """{key: row number} from column A, excluding the header."""
        data = self._call("GET", f"/values/{quote(self._range(tab, 'A:A'), safe='')}")
        return {row[0]: number for number, row in enumerate(data.get("values", []), 1) if row and number > 1}

    def write(self, tab, rows):
        """rows: {row number: cells}. RAW input means user text is never evaluated as a formula."""
        if rows:
            self._call("POST", "/values:batchUpdate", json={"valueInputOption": "RAW", "data": [
                {"range": self._range(tab, f"A{n}:{column(len(cells))}{n}"), "values": [cells]}
                for n, cells in rows.items()]})

    def append(self, tab, rows):
        if rows:
            self._call("POST", f"/values/{quote(self._range(tab, 'A1'), safe='')}:append",
                       params={"valueInputOption": "RAW", "insertDataOption": "INSERT_ROWS"}, json={"values": rows})

    def delete_rows(self, sheet_id, numbers):
        if numbers:
            self._call("POST", ":batchUpdate", json={"requests": [
                {"deleteDimension": {"range": {"sheetId": sheet_id, "dimension": "ROWS",
                                               "startIndex": n - 1, "endIndex": n}}}
                for n in sorted(numbers, reverse=True)]})
