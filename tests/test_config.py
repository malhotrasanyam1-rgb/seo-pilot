import json

import pytest

from seo_pilot import config


def test_roundtrip(tmp_path):
    cfg = config.SiteConfig(site_url="https://example.com", authors=[config.Author(name="Jo", bio="Plumber 20y")])
    path = config.save(cfg, tmp_path / "c.json")
    loaded = config.load(path)
    assert loaded.site_url == "https://example.com/"
    assert loaded.authors[0].name == "Jo"
    assert loaded.domain == "example.com"


def test_rejects_secrets(tmp_path):
    p = tmp_path / "c.json"
    p.write_text(json.dumps({"site_url": "https://x.com/", "api_key": "abc"}))
    with pytest.raises(ValueError, match="Secrets"):
        config.load(p)


def test_rejects_bad_values():
    with pytest.raises(ValueError):
        config.SiteConfig.from_dict({"site_url": "example.com"})
    with pytest.raises(ValueError):
        config.SiteConfig.from_dict({"site_url": "https://x.com/", "ga4_property_id": "G-123"})
    with pytest.raises(ValueError, match="Unknown"):
        config.SiteConfig.from_dict({"site_url": "https://x.com/", "nope": 1})


def test_secret_status(monkeypatch):
    monkeypatch.setenv("PAGESPEED_API_KEY", "x")
    assert config.secret_status()["PAGESPEED_API_KEY"] is True
