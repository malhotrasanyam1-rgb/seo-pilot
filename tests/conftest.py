import pytest

from seo_pilot.config import SiteConfig
from seo_pilot.crawler import Page, parse

ROOT = "https://example.com/"


def make_page(url, html, status=200, depth=1):
    p = Page(url=url, status=status, final_url=url, content_type="text/html", depth=depth)
    return parse(p, html, ROOT)


@pytest.fixture
def cfg(tmp_path):
    return SiteConfig(site_url=ROOT, gsc_property="sc-domain:example.com", business_name="Acme Plumbing",
                      business_type="local business", country="US", excel_dir=str(tmp_path / "reports"))
