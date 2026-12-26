"""Independent data connectors for World Bank, FRED, GDELT, and Our World in Data."""

from typing import Any, Dict, List
from app.connectors.base import BaseConnector
from app.core.config import get_settings


class WorldBankConnector(BaseConnector):
    def __init__(self):
        super().__init__("world_bank", get_settings().WORLD_BANK_BASE_URL)

    def fetch_indicator(self, country_iso3: str, indicator_code: str) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/country/{country_iso3}/indicator/{indicator_code}"
        payload = self.fetch_json(url, params={"format": "json", "per_page": 60})
        if not isinstance(payload, list) or len(payload) < 2 or not payload[1]:
            return []
        rows = []
        for item in payload[1]:
            if item.get("value") is not None:
                rows.append({"period": str(item["date"]), "value": float(item["value"])})
        return sorted(rows, key=lambda r: r["period"])


class FREDConnector(BaseConnector):
    def __init__(self):
        super().__init__("fred", get_settings().FRED_BASE_URL)

    def fetch_series(self, series_id: str) -> List[Dict[str, Any]]:
        api_key = get_settings().FRED_API_KEY
        if not api_key:
            raise RuntimeError("FRED_API_KEY is not configured in environment.")
        url = f"{self.base_url}/series/observations"
        payload = self.fetch_json(url, params={"series_id": series_id, "api_key": api_key, "file_type": "json"})
        rows = []
        for obs in payload.get("observations", []):
            val = obs.get("value")
            if val not in (None, "."):
                rows.append({"period": obs["date"][:7], "value": float(val)})
        return rows


class GDELTConnector(BaseConnector):
    def __init__(self):
        super().__init__("gdelt", get_settings().GDELT_BASE_URL)

    def fetch_articles(self, query: str = "inflation OR recession OR sovereign debt", max_records: int = 15) -> List[Dict[str, Any]]:
        payload = self.fetch_json(
            self.base_url,
            params={"query": query, "mode": "artlist", "maxrecords": max_records, "format": "json"},
        )
        return payload.get("articles", [])


class OWIDConnector(BaseConnector):
    def __init__(self):
        super().__init__("owid", get_settings().OWID_BASE_URL)

    def metadata_url(self, slug: str) -> str:
        return f"{self.base_url}/{slug}.csv"
