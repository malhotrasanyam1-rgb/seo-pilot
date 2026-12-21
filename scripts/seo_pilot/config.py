"""Site configuration: one JSON file per site, secrets only from the environment.

The config file holds the site profile and preferences. It never holds keys or
tokens. Those come from environment variables (cloud secrets / GitHub secrets).
"""
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path

DEFAULT_PATH = Path(os.environ.get("SEO_PILOT_CONFIG", "seo-pilot.config.json"))

# Environment variables seo-pilot reads. Listed here so `doctor` can report them.
SECRET_ENV = {
    "GOOGLE_SERVICE_ACCOUNT_JSON": "Service account key (JSON text) for Search Console, GA4 and Sheets",
    "GOOGLE_APPLICATION_CREDENTIALS": "Path to a service account key file (alternative to the JSON text)",
    "GOOGLE_OAUTH_CLIENT_ID": "OAuth client id (alternative to a service account)",
    "GOOGLE_OAUTH_CLIENT_SECRET": "OAuth client secret",
    "GOOGLE_OAUTH_REFRESH_TOKEN": "OAuth refresh token",
    "PAGESPEED_API_KEY": "Optional key for PageSpeed Insights and CrUX (free, raises quota)",
    "BING_WEBMASTER_API_KEY": "Optional Bing Webmaster Tools API key (free)",
    "INDEXNOW_KEY": "Optional IndexNow key hosted at https://<site>/<key>.txt",
    "DATAFORSEO_LOGIN": "Optional, paid: DataForSEO login",
    "DATAFORSEO_PASSWORD": "Optional, paid: DataForSEO password",
    "SEO_PILOT_SMTP_URL": "Optional SMTP URL for alert emails, e.g. smtps://user:pass@smtp.example.com:465",
}

FORBIDDEN_KEYS = {"password", "secret", "token", "api_key", "apikey", "private_key", "refresh_token"}


@dataclass
class Author:
    name: str
    bio: str = ""
    credentials: str = ""
    url: str = ""
    same_as: list[str] = field(default_factory=list)


@dataclass
class SiteConfig:
    site_url: str                      # https://www.example.com/
    gsc_property: str = ""             # sc-domain:example.com or https://www.example.com/
    ga4_property_id: str = ""          # numeric, e.g. 123456789
    spreadsheet_id: str = ""           # Google Sheet that receives every report
    excel_dir: str = "reports"         # where .xlsx copies are written
    business_name: str = ""
    business_type: str = ""            # local business, SaaS, ecommerce, publisher, service...
    audience: str = ""
    brand_voice: str = ""
    country: str = ""
    language: str = "en"
    money_pages: list[str] = field(default_factory=list)
    competitors: list[str] = field(default_factory=list)
    authors: list[Author] = field(default_factory=list)
    ymyl: bool = False                 # health, finance, legal, safety topics
    dataforseo_monthly_cap_usd: float = 0.0   # 0 = paid data disabled
    alert_email: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "SiteConfig":
        data = dict(data)
        _reject_secrets(data)
        authors = [Author(**a) for a in data.pop("authors", [])]
        known = {f for f in cls.__dataclass_fields__}
        unknown = set(data) - known
        if unknown:
            raise ValueError(f"Unknown config keys: {sorted(unknown)}")
        cfg = cls(**data, authors=authors)
        cfg.validate()
        return cfg

    def validate(self) -> None:
        if not self.site_url.startswith(("http://", "https://")):
            raise ValueError("site_url must start with http:// or https://")
        if not self.site_url.endswith("/"):
            self.site_url += "/"
        if self.ga4_property_id and not self.ga4_property_id.isdigit():
            raise ValueError("ga4_property_id must be the numeric property id")
        if self.dataforseo_monthly_cap_usd < 0:
            raise ValueError("dataforseo_monthly_cap_usd cannot be negative")

    @property
    def domain(self) -> str:
        from urllib.parse import urlparse
        return urlparse(self.site_url).netloc.lower().removeprefix("www.")


def _reject_secrets(data: dict, path: str = "") -> None:
    for key, value in data.items():
        if key.lower() in FORBIDDEN_KEYS:
            raise ValueError(f"Secrets do not belong in the config file ({path}{key}). Use environment variables.")
        if isinstance(value, dict):
            _reject_secrets(value, f"{path}{key}.")


def load(path: Path | str = DEFAULT_PATH) -> SiteConfig:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"No config at {path}. Run the seo-setup skill first.")
    return SiteConfig.from_dict(json.loads(path.read_text()))


def save(cfg: SiteConfig, path: Path | str = DEFAULT_PATH) -> Path:
    cfg.validate()
    path = Path(path)
    path.write_text(json.dumps(cfg.to_dict(), indent=2) + "\n")
    return path


def secret_status() -> dict[str, bool]:
    return {name: bool(os.environ.get(name)) for name in SECRET_ENV}
