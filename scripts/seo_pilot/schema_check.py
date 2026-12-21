"""Schema quality per page type: right type, required + recommended fields, matches
visible content, rich-result eligibility, score, and corrected JSON-LD.

Field lists follow schema.org and Google Search Central structured data docs.
Rich-result notes reflect Google's status as of late 2026 (see
skills/seo-schema/references/schema-types.md for sources and dates).
"""
from __future__ import annotations

import copy
import re
from urllib.parse import urlparse

from .crawler import Page

# type -> (required, recommended, google_rich_result)
SPECS: dict[str, tuple[list[str], list[str], str]] = {
    "Organization": (["name", "url"], ["logo", "sameAs", "contactPoint", "address", "description", "legalName", "foundingDate"],
                     "Knowledge panel signals and logo"),
    "LocalBusiness": (["name", "address"], ["telephone", "url", "geo", "openingHoursSpecification", "priceRange", "image",
                                            "sameAs", "aggregateRating", "areaServed"], "Local business details"),
    "WebSite": (["name", "url"], ["publisher", "inLanguage", "alternateName"], "Site name in results"),
    "WebPage": (["name", "url"], ["description", "isPartOf", "breadcrumb", "dateModified", "inLanguage"], "None (context only)"),
    "Article": (["headline", "author", "datePublished"], ["image", "dateModified", "publisher", "mainEntityOfPage", "description",
                                                          "articleSection", "wordCount"], "Article enhancements"),
    "BlogPosting": (["headline", "author", "datePublished"], ["image", "dateModified", "publisher", "mainEntityOfPage",
                                                              "description", "wordCount"], "Article enhancements"),
    "NewsArticle": (["headline", "author", "datePublished"], ["image", "dateModified", "publisher", "mainEntityOfPage"],
                    "Top stories / Article enhancements"),
    "Service": (["name", "provider"], ["serviceType", "areaServed", "description", "offers", "url", "image"], "None (context only)"),
    "Product": (["name"], ["image", "description", "sku", "brand", "offers", "aggregateRating", "review", "gtin"],
                "Product snippets / merchant listings"),
    "Offer": (["price", "priceCurrency"], ["availability", "url", "priceValidUntil", "itemCondition"], "Part of Product"),
    "FAQPage": (["mainEntity"], [], "No Google rich result since May 2026; still readable by other engines and AI assistants"),
    "BreadcrumbList": (["itemListElement"], [], "Breadcrumb trail"),
    "Person": (["name"], ["url", "jobTitle", "sameAs", "worksFor", "image", "description", "knowsAbout"], "Author/entity signals"),
    "Event": (["name", "startDate", "location"], ["endDate", "eventStatus", "eventAttendanceMode", "image", "description",
                                                   "offers", "organizer", "performer"], "Event listings"),
    "Recipe": (["name", "image"], ["author", "datePublished", "description", "recipeIngredient", "recipeInstructions",
                                    "totalTime", "recipeYield", "nutrition", "aggregateRating"], "Recipe rich result"),
    "JobPosting": (["title", "description", "datePosted", "hiringOrganization", "jobLocation"],
                   ["validThrough", "employmentType", "baseSalary", "identifier"], "Job listings"),
    "VideoObject": (["name", "thumbnailUrl", "uploadDate"], ["description", "duration", "contentUrl", "embedUrl"], "Video results"),
    "Review": (["itemReviewed", "reviewRating", "author"], ["datePublished", "reviewBody"], "Review snippet"),
    "SoftwareApplication": (["name", "offers"], ["aggregateRating", "applicationCategory", "operatingSystem"], "Software app"),
    "Course": (["name", "description"], ["provider", "offers", "hasCourseInstance"], "Course list"),
    "ProfilePage": (["mainEntity"], ["dateCreated", "dateModified"], "Profile page"),
    "CollectionPage": (["name", "url"], ["description", "mainEntity"], "None (context only)"),
}
LOCAL_SUBTYPES = {"Restaurant", "Dentist", "Store", "AutoRepair", "LegalService", "MedicalBusiness", "Plumber",
                  "Electrician", "HomeAndConstructionBusiness", "ProfessionalService", "RealEstateAgent", "HealthAndBeautyBusiness",
                  "FinancialService", "AccountingService", "Attorney", "Physician", "HVACBusiness", "RoofingContractor"}
ARTICLE_TYPES = {"Article", "BlogPosting", "NewsArticle", "TechArticle", "Report"}
DEPRECATED = {"HowTo": "HowTo rich results were removed in 2023", "SpecialAnnouncement": "Removed 2025",
              "ClaimReview": "Fact-check rich result removed 2025", "EstimatedSalary": "Removed 2025",
              "VehicleListing": "Removed 2025", "LearningResource": "Learning video removed 2025",
              "Book": "Book actions removed 2025"}

# expected types per page type (first = primary)
EXPECTED: dict[str, list[str]] = {
    "home": ["Organization|LocalBusiness", "WebSite"],
    "about": ["Organization|LocalBusiness", "WebPage"],
    "contact": ["Organization|LocalBusiness", "WebPage"],
    "local_business": ["LocalBusiness"],
    "service": ["Service", "BreadcrumbList"],
    "article": ["Article|BlogPosting|NewsArticle", "BreadcrumbList"],
    "product": ["Product", "BreadcrumbList"],
    "category": ["CollectionPage", "BreadcrumbList"],
    "author": ["ProfilePage|Person"],
    "faq": ["FAQPage"],
    "event": ["Event"],
    "job": ["JobPosting"],
    "recipe": ["Recipe"],
    "page": ["WebPage", "BreadcrumbList"],
}

URL_HINTS = [
    (r"/(blog|news|articles?|posts?|insights|guides?|resources)/.+", "article"),
    (r"/(products?|shop|store)/.+", "product"),
    (r"/(category|categories|collections?|tag)/", "category"),
    (r"/(services?|solutions?|what-we-do)/.+", "service"),
    (r"/(authors?|team)/.+", "author"),
    (r"/(faqs?|frequently-asked-questions)/?$", "faq"),
    (r"/(events?)/.+", "event"),
    (r"/(jobs?|careers?)/.+", "job"),
    (r"/(recipes?)/.+", "recipe"),
    (r"/(about|about-us|company|who-we-are)/?$", "about"),
    (r"/(contact|contact-us)/?$", "contact"),
    (r"/(locations?|branches|stores?)/.+", "local_business"),
]


def types_of(item: dict) -> list[str]:
    t = item.get("@type", [])
    return [t] if isinstance(t, str) else list(t)


def detect_page_type(page: Page, business_type: str = "") -> str:
    path = urlparse(page.final_url or page.url).path or "/"
    if path in ("", "/"):
        return "home"
    for pattern, kind in URL_HINTS:
        if re.search(pattern, path, re.I):
            return kind
    existing = {t for item in page.jsonld for t in types_of(item)}
    if existing & ARTICLE_TYPES:
        return "article"
    if "Product" in existing:
        return "product"
    if re.search(r"\b(add to cart|buy now|in stock)\b", page.text, re.I):
        return "product"
    if re.search(r"\b(by|written by|author)\b.{0,40}\b(published|updated)\b", page.text[:2000], re.I):
        return "article"
    if "local" in business_type.lower() and re.search(r"\b(opening hours|directions|visit us)\b", page.text, re.I):
        return "local_business"
    return "page"


def _flatten(items: list[dict]) -> list[dict]:
    out = []
    for item in items:
        if not isinstance(item, dict):
            continue
        out.append(item)
        for v in item.values():
            if isinstance(v, dict) and "@type" in v:
                out.extend(_flatten([v]))
            elif isinstance(v, list):
                out.extend(_flatten([x for x in v if isinstance(x, dict) and "@type" in x]))
    return out


def _spec_for(t: str):
    if t in SPECS:
        return SPECS[t]
    if t in LOCAL_SUBTYPES:
        return SPECS["LocalBusiness"]
    if t in ARTICLE_TYPES:
        return SPECS["Article"]
    return None


def _matches(expected: str, present: set[str]) -> bool:
    for option in expected.split("|"):
        if option in present:
            return True
        if option == "LocalBusiness" and present & LOCAL_SUBTYPES:
            return True
        if option == "Article" and present & ARTICLE_TYPES:
            return True
    return False


def _norm(s: str) -> str:
    return re.sub(r"\W+", " ", str(s)).strip().lower()


def check_page(page: Page, business_type: str = "") -> dict:
    page_type = detect_page_type(page, business_type)
    items = _flatten(page.jsonld)
    present = {t for i in items for t in types_of(i)}
    findings: list[str] = []
    score = 100
    if page.jsonld_errors:
        findings += page.jsonld_errors
        score -= 30
    for exp in EXPECTED[page_type]:
        if not _matches(exp, present):
            findings.append(f"Missing expected type for a {page_type} page: {exp.replace('|', ' or ')}")
            score -= 25 if exp == EXPECTED[page_type][0] else 10
    eligible = []
    top_level = {id(i) for i in page.jsonld}
    for i in page.jsonld:
        if "@graph" in i:
            top_level |= {id(x) for x in i["@graph"] if isinstance(x, dict)}
    text = _norm(page.text + " " + page.title + " " + " ".join(h for _, h in page.headings))
    for item in items:
        for t in types_of(item):
            if t in DEPRECATED:
                findings.append(f"{t}: {DEPRECATED[t]}; keep only if it helps other engines")
            spec = _spec_for(t)
            if not spec:
                continue
            required, recommended, rich = spec
            miss_req = [f for f in required if not item.get(f)]
            miss_rec = [f for f in recommended if not item.get(f)]
            if miss_req:
                findings.append(f"{t}: missing required {', '.join(miss_req)}")
                score -= 15 * len(miss_req)
            if miss_rec and id(item) in top_level:
                findings.append(f"{t}: missing recommended {', '.join(miss_rec)}")
                score -= min(15, 3 * len(miss_rec))
            if not miss_req and rich and not rich.startswith(("None", "No ")):
                eligible.append(f"{t}: {rich}")
            # visible-content match
            for key in ("headline", "name"):
                val = item.get(key)
                if isinstance(val, str) and t not in ("Organization", "WebSite", "Person", "Offer") and len(val) > 3 \
                        and _norm(val) not in text and _norm(val)[:40] not in text:
                    findings.append(f"{t}.{key} does not appear on the page: \"{val[:80]}\"")
                    score -= 10
            if t == "FAQPage":
                for q in (item.get("mainEntity") or []):
                    qn = q.get("name", "") if isinstance(q, dict) else ""
                    if qn and _norm(qn) not in text:
                        findings.append(f"FAQ question not visible on page: \"{qn[:80]}\"")
                        score -= 5
            author = item.get("author")
            if t in ARTICLE_TYPES and author:
                names = [a.get("name", "") if isinstance(a, dict) else str(a) for a in (author if isinstance(author, list) else [author])]
                if isinstance(author, str):
                    findings.append(f"{t}.author should be a Person object with name and url, not a string")
                    score -= 5
                for n in names:
                    if n and _norm(n) not in text:
                        findings.append(f"Author \"{n}\" is not named on the page (add a visible byline)")
                        score -= 5
            for dkey in ("datePublished", "dateModified", "uploadDate", "startDate"):
                v = item.get(dkey)
                if v and not re.match(r"^\d{4}-\d{2}-\d{2}", str(v)):
                    findings.append(f"{t}.{dkey} is not ISO 8601: {v}")
                    score -= 5
    return {"url": page.url, "page_type": page_type, "types_found": ", ".join(sorted(present)) or "(none)",
            "score": max(0, score), "rich_result_eligible": "; ".join(eligible), "findings": findings}


def corrected_jsonld(page: Page, cfg, page_type: str | None = None) -> dict:
    """Build a corrected JSON-LD graph: keeps existing values, fills what the page/config can prove,
    marks unknowns with TODO so nothing is invented."""
    page_type = page_type or detect_page_type(page, getattr(cfg, "business_type", ""))
    url = page.final_url or page.url
    site = cfg.site_url
    org_type = "LocalBusiness" if "local" in (cfg.business_type or "").lower() else "Organization"
    org = {"@type": org_type, "@id": f"{site}#organization", "name": cfg.business_name or "TODO: business name",
           "url": site, "logo": "TODO: absolute logo URL", "sameAs": []}
    if org_type == "LocalBusiness":
        org.update(address={"@type": "PostalAddress", "streetAddress": "TODO", "addressLocality": "TODO",
                            "postalCode": "TODO", "addressCountry": cfg.country or "TODO"}, telephone="TODO")
    existing = {t: i for i in _flatten(page.jsonld) for t in types_of(i)}
    graph: list[dict] = []

    def merge(base: dict, t: str) -> dict:
        found = existing.get(t)
        if found:
            out = copy.deepcopy(found)
            for k, v in base.items():
                out.setdefault(k, v)
            return out
        return base

    crumbs = _breadcrumbs(url, site, page.title)
    if page_type in ("home", "about", "contact", "local_business"):
        graph.append(merge(org, org_type))
        if page_type == "home":
            graph.append(merge({"@type": "WebSite", "@id": f"{site}#website", "name": cfg.business_name or "TODO",
                                "url": site, "publisher": {"@id": f"{site}#organization"}, "inLanguage": cfg.language}, "WebSite"))
    elif page_type == "article":
        author = cfg.authors[0] if cfg.authors else None
        graph.append(merge({
            "@type": "BlogPosting" if "/blog" in url else "Article",
            "headline": (page.h1[0] if page.h1 else page.title)[:110],
            "description": page.meta_description,
            "author": {"@type": "Person", "name": author.name if author else "TODO: author name",
                       "url": author.url if author and author.url else "TODO: author page URL"},
            "datePublished": "TODO: YYYY-MM-DD", "dateModified": "TODO: YYYY-MM-DD",
            "image": next((s for s, _ in page.images if s), "TODO: image URL"),
            "publisher": {"@id": f"{site}#organization"}, "mainEntityOfPage": url, "wordCount": page.word_count,
        }, "Article"))
        graph.append(crumbs)
    elif page_type == "service":
        graph.append(merge({"@type": "Service", "name": page.h1[0] if page.h1 else page.title,
                            "description": page.meta_description, "provider": {"@id": f"{site}#organization"},
                            "areaServed": cfg.country or "TODO", "url": url}, "Service"))
        graph.append(crumbs)
    elif page_type == "product":
        graph.append(merge({"@type": "Product", "name": page.h1[0] if page.h1 else page.title,
                            "description": page.meta_description, "image": next((s for s, _ in page.images if s), "TODO"),
                            "brand": {"@type": "Brand", "name": cfg.business_name or "TODO"},
                            "offers": {"@type": "Offer", "price": "TODO", "priceCurrency": "TODO",
                                       "availability": "https://schema.org/InStock", "url": url}}, "Product"))
        graph.append(crumbs)
    else:
        graph.append(merge({"@type": "WebPage", "name": page.title, "url": url, "description": page.meta_description,
                            "isPartOf": {"@id": f"{site}#website"}}, "WebPage"))
        graph.append(crumbs)
    return {"@context": "https://schema.org", "@graph": graph}


def _breadcrumbs(url: str, site: str, title: str) -> dict:
    path = [p for p in urlparse(url).path.split("/") if p]
    items, acc = [{"@type": "ListItem", "position": 1, "name": "Home", "item": site}], site.rstrip("/")
    for i, seg in enumerate(path, start=2):
        acc += "/" + seg
        name = title if i == len(path) + 1 and title else seg.replace("-", " ").title()
        items.append({"@type": "ListItem", "position": i, "name": name, "item": acc + ("/" if url.endswith("/") else "")})
    return {"@type": "BreadcrumbList", "itemListElement": items}
