"""Optional paid data (DataForSEO) behind a hard monthly spend cap.

Nothing here runs unless DATAFORSEO_LOGIN/PASSWORD are set AND the site config has
dataforseo_monthly_cap_usd > 0. Every call is estimated first; if the estimate would
push this month's spend over the cap, the call is refused.
"""
from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path

LEDGER = Path(os.environ.get("SEO_PILOT_LEDGER", ".seo-pilot/spend.json"))

# Approximate list prices (USD) per task; check dataforseo.com/pricing before raising caps.
PRICES = {
    "serp_google_organic_live": 0.002,
    "keywords_search_volume": 0.075,       # per task of up to 1000 keywords
    "backlinks_summary": 0.02,
    "backlinks_referring_domains": 0.02,
    "backlinks_domain_intersection": 0.05,
}


class SpendCapExceeded(RuntimeError):
    pass


def _ledger() -> dict:
    return json.loads(LEDGER.read_text()) if LEDGER.exists() else {}


def month_spend(today: date | None = None) -> float:
    return _ledger().get((today or date.today()).strftime("%Y-%m"), 0.0)


def check(cap: float, endpoint: str, units: int = 1, today: date | None = None) -> float:
    if cap <= 0:
        raise SpendCapExceeded("Paid data is off (dataforseo_monthly_cap_usd is 0).")
    cost = PRICES[endpoint] * units
    if month_spend(today) + cost > cap:
        raise SpendCapExceeded(f"{endpoint} would cost ~${cost:.2f}; this month ${month_spend(today):.2f} of ${cap:.2f} cap used.")
    return cost


def record(cost: float, today: date | None = None) -> None:
    led = _ledger()
    key = (today or date.today()).strftime("%Y-%m")
    led[key] = round(led.get(key, 0.0) + cost, 4)
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(json.dumps(led, indent=2))


def call(cap: float, endpoint: str, path: str, payload: list[dict], units: int = 1) -> dict:
    import requests
    login, pw = os.environ.get("DATAFORSEO_LOGIN"), os.environ.get("DATAFORSEO_PASSWORD")
    if not (login and pw):
        raise SpendCapExceeded("DataForSEO credentials are not set.")
    cost = check(cap, endpoint, units)
    resp = requests.post(f"https://api.dataforseo.com/v3/{path}", auth=(login, pw), json=payload, timeout=120)
    resp.raise_for_status()
    data = resp.json()
    record(float(data.get("cost", cost)))
    return data


def serp_urls(cap: float, keyword: str, location_code: int = 2840, language_code: str = "en") -> list[str]:
    data = call(cap, "serp_google_organic_live", "serp/google/organic/live/regular",
                [{"keyword": keyword, "location_code": location_code, "language_code": language_code, "depth": 10}])
    items = (data.get("tasks") or [{}])[0].get("result", [{}])[0].get("items", []) or []
    return [i["url"] for i in items if i.get("type") == "organic"][:10]
