"""seo-pilot command line. Skills call these commands; GitHub Actions calls `scheduled`.

    python -m seo_pilot <command> [options]      (or the `seo-pilot` launcher)
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date, timedelta
from pathlib import Path

from . import config as cfgmod
from .outputs import Report, publish


def _cfg(args):
    return cfgmod.load(args.config)


def _client():
    from .google_api import GoogleClient
    return GoogleClient()


def _print(result: dict) -> None:
    print(json.dumps(result, indent=2, default=str))


def _read_csv(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# --------------------------------------------------------------------- commands
def cmd_doctor(args) -> int:
    status = cfgmod.secret_status()
    out = {"secrets_set": [k for k, v in status.items() if v], "secrets_missing": [k for k, v in status.items() if not v]}
    try:
        cfg = _cfg(args)
        out["config"] = "ok"
        out["site"] = cfg.site_url
    except Exception as exc:
        out["config"] = f"problem: {exc}"
        cfg = None
    if cfg and (status["GOOGLE_SERVICE_ACCOUNT_JSON"] or status["GOOGLE_APPLICATION_CREDENTIALS"] or status["GOOGLE_OAUTH_REFRESH_TOKEN"]):
        try:
            c = _client()
            sites = [s["siteUrl"] for s in c.gsc_sites()]
            out["search_console_properties"] = sites
            out["search_console"] = "ok" if cfg.gsc_property in sites else f"property {cfg.gsc_property!r} not shared with these credentials"
            if cfg.spreadsheet_id:
                c.sheets_meta(cfg.spreadsheet_id)
                out["sheets"] = "ok"
        except Exception as exc:
            out["google"] = f"problem: {exc}"
    _print(out)
    return 0


def cmd_setup(args) -> int:
    profile = json.loads(Path(args.profile).read_text()) if args.profile else {}
    if args.site:
        profile["site_url"] = args.site
    cfg = cfgmod.SiteConfig.from_dict(profile)
    path = cfgmod.save(cfg, args.config)
    rep = Report("Site profile", cfg.site_url)
    d = cfg.to_dict()
    rows = [{"field": k, "value": v if not isinstance(v, list) else json.dumps(v)} for k, v in d.items()]
    rep.add("Site Profile", rows)
    _print({"config": str(path), **publish(rep, cfg, "site-profile")})
    return 0


def cmd_report(args) -> int:
    from .reports import fetch_and_run
    today = date.fromisoformat(args.date) if args.date else date.today()
    _print(fetch_and_run(_cfg(args), args.kind, today))
    return 0


def cmd_audit(args) -> int:
    from . import audit, crawler, schema_check
    from .google_api import pagespeed
    cfg = _cfg(args)
    sitemap = crawler.sitemap_urls(cfg.site_url)
    known = list(sitemap)
    gsc_pages = []
    if not args.no_google and cfg.gsc_property:
        try:
            c = _client()
            end = date.today() - timedelta(days=3)
            gsc_pages = c.gsc_query(cfg.gsc_property, end - timedelta(days=89), end, ["page"])
            known += [r["page"] for r in gsc_pages]
        except Exception as exc:
            print(f"Search Console skipped: {exc}", file=sys.stderr)
    pages = crawler.crawl(cfg.site_url, max_pages=args.max_pages, seeds=sitemap[: args.max_pages])
    root_page = pages.get(crawler.normalize(cfg.site_url))
    if root_page is None or root_page.error or not root_page.status:
        print(json.dumps({"error": f"Could not fetch the home page: {root_page.error if root_page else 'not crawled'}"}))
        return 1
    complete = len(pages) < args.max_pages
    issues = audit.run_checks(pages, sitemap=sitemap, money_pages=cfg.money_pages, known_urls=known, crawl_complete=complete)
    cwv_rows = []
    targets = (cfg.money_pages or []) + [r["page"] for r in sorted(gsc_pages, key=lambda r: -r["clicks"])[:5]] or [cfg.site_url]
    for url in list(dict.fromkeys(targets))[: args.psi_pages]:
        try:
            r = pagespeed(url)
            cwv_rows.append(r)
            if any(v is not None and audit_rating(m, v) == "poor" for m, v in (("lcp_ms", r["lcp_ms"]), ("inp_ms", r["inp_ms"]), ("cls", r["cls"]))):
                issues.append(audit.Issue("cwv_poor", url, f"LCP {r['lcp_ms']} INP {r['inp_ms']} CLS {r['cls']}"))
        except Exception as exc:
            cwv_rows.append({"url": url, "error": str(exc)[:200]})
    if args.render_check:
        for url in list(pages)[: args.render_check]:
            html = audit.rendered_html(url)
            if html is None:
                break
            raw = crawler.net.get(url).text
            d = audit.render_diff(raw, html)
            if d["js_dependent"]:
                issues.append(audit.Issue("js_dependent", url, f"changed: {d['changed']}, +{d['word_gain']:.0%} words"))
    rows = audit.rank(issues)
    rep = Report("Technical SEO audit", cfg.site_url)
    score = audit.health_score(rows, len(pages))
    rep.add("Summary", audit.summary(rows), note=f"Health score {score}/100 across {len(pages)} crawled pages. Priority = impact x 2 / effort."
            + ("" if complete else f" Crawl stopped at --max-pages {args.max_pages}; orphan check skipped."))
    rep.add("Issues", rows)
    rep.add("Pages", audit.page_rows(pages))
    rep.add("Core Web Vitals", cwv_rows)
    rep.add("Fetch errors", [{"url": u, "error": p.error} for u, p in pages.items() if p.error], columns=["url", "error"])
    schema_rows = [schema_check.check_page(p, cfg.business_type) for p in pages.values() if p.status == 200 and p.text]
    rep.add("Schema", [{**r, "findings": " | ".join(r["findings"])} for r in schema_rows])
    _print({"health_score": score, "pages": len(pages), "issues": len(rows), **publish(rep, cfg, "technical-audit", prefix="Audit ")})
    return 0


def audit_rating(metric, value):
    from .google_api import cwv_rating
    return cwv_rating(metric, value)


def cmd_schema(args) -> int:
    from . import crawler, schema_check
    cfg = _cfg(args)
    urls = args.url or [cfg.site_url]
    rows, fixes = [], []
    for u in urls:
        page, _ = crawler.fetch_page(crawler.normalize(u), cfg.site_url)
        r = schema_check.check_page(page, cfg.business_type)
        rows.append({**r, "findings": " | ".join(r["findings"])})
        fixes.append({"url": u, "page_type": r["page_type"],
                      "corrected_jsonld": json.dumps(schema_check.corrected_jsonld(page, cfg, r["page_type"]), indent=2)})
    rep = Report("Schema quality", cfg.site_url).add("Schema scores", rows).add("Corrected JSON-LD", fixes)
    _print({"pages": rows, **publish(rep, cfg, "schema", prefix="Schema ")})
    return 0


def cmd_cannibalization(args) -> int:
    from . import cannibalization
    cfg = _cfg(args)
    end = date.today() - timedelta(days=3)
    rows = _client().gsc_query(cfg.gsc_property, end - timedelta(days=89), end, ["query", "page"])
    found = cannibalization.detect(rows, cfg.money_pages, min_impressions=args.min_impressions)
    changes = cannibalization.diff_snapshot(found, Path(".seo-pilot/cannibalization.json"))
    rep = Report("Cannibalization", cfg.site_url)
    rep.add("Cannibalization", found, note="Last 90 days. Query >= 100 impressions; 2+ pages each >= 15% of impressions at avg position >= 4.")
    rep.add("By page pair", cannibalization.summary_by_page_pair(found))
    rep.add("Changes since last run", changes)
    _print({"conflicts": len(found), **publish(rep, cfg, "cannibalization", prefix="Cannibal ")})
    return 0


def cmd_keywords(args) -> int:
    from . import clustering, paid
    cfg = _cfg(args)
    kws: list[dict] = []
    if args.input:
        for r in _read_csv(args.input):
            k = {"keyword": r.get("keyword") or r.get("query") or r.get("Keyword")}
            for f in ("volume", "impressions", "clicks", "position", "difficulty"):
                if r.get(f):
                    k[f] = float(r[f])
            if r.get("page"):
                k["page"] = r["page"]
            if r.get("serp"):
                k["serp"] = r["serp"].split("|")
            kws.append(k)
    else:
        end = date.today() - timedelta(days=3)
        rows = _client().gsc_query(cfg.gsc_property, end - timedelta(days=89), end, ["query", "page"])
        best: dict[str, dict] = {}
        for r in rows:
            b = best.setdefault(r["query"], {"keyword": r["query"], "impressions": 0, "clicks": 0, "position": r["position"], "page": r["page"]})
            b["impressions"] += r["impressions"]
            b["clicks"] += r["clicks"]
            if r["position"] < b["position"]:
                b["position"], b["page"] = r["position"], r["page"]
        kws = [k for k in best.values() if k["impressions"] >= args.min_impressions]
    if args.serp:
        for k in kws[: args.serp]:
            try:
                k["serp"] = paid.serp_urls(cfg.dataforseo_monthly_cap_usd, k["keyword"])
            except paid.SpendCapExceeded as exc:
                print(f"SERP fetch stopped: {exc}", file=sys.stderr)
                break
    annotated = clustering.cluster(kws, brand_terms=[cfg.business_name] if cfg.business_name else None)
    sheet = clustering.cluster_sheet(annotated)
    Path(".seo-pilot").mkdir(exist_ok=True)
    Path(".seo-pilot/clusters.json").write_text(json.dumps(sheet))
    rep = Report("Keyword clusters", cfg.site_url).add("Clusters", sheet).add("Keywords", [
        {k: v for k, v in a.items() if k != "serp"} for a in annotated])
    _print({"keywords": len(kws), "clusters": len(sheet), **publish(rep, cfg, "keyword-clusters", prefix="KW ")})
    return 0


def cmd_topical(args) -> int:
    from . import crawler, topical
    cfg = _cfg(args)
    clusters = json.loads(Path(args.clusters).read_text())

    def site_text(root: str) -> dict[str, str]:
        pages = crawler.crawl(root, max_pages=args.max_pages, seeds=crawler.sitemap_urls(root)[: args.max_pages], delay=0.5)
        return {u: f"{p.title} {' '.join(h for _, h in p.headings)} {p.text[:3000]}" for u, p in pages.items() if p.status == 200 and p.text}

    ours = site_text(cfg.site_url)
    comps = {}
    for d in (args.competitor or cfg.competitors)[:5]:
        root = d if d.startswith("http") else f"https://{d}/"
        try:
            comps[crawler.urlparse(root).netloc] = site_text(root)
        except Exception as exc:
            print(f"Skipped {d}: {exc}", file=sys.stderr)
    res = topical.coverage(topical.assign_pillars(clusters), ours, comps)
    pct_rows = [{"site": k, "coverage_pct": v} for k, v in res["coverage_pct"].items()]
    rep = Report("Topical map", cfg.site_url)
    rep.add("Coverage", pct_rows, note="Share of topic clusters each site has a page for.")
    rep.add("Topical map", res["rows"]).add("Missing pages", topical.missing_pages(res["rows"]))
    _print({"coverage": res["coverage_pct"], **publish(rep, cfg, "topical-map", prefix="Topics ")})
    return 0


def cmd_guardrails(args) -> int:
    from . import guardrails
    md = Path(args.article).read_text(encoding="utf-8")
    brief = guardrails.Brief(**json.loads(Path(args.brief).read_text()))
    card = guardrails.scorecard(guardrails.check_all(md, brief))
    if args.config and Path(args.config).exists() and args.publish:
        cfg = _cfg(args)
        rep = Report(f"Guardrail scorecard: {brief.keyword}", cfg.site_url).add("Scorecard", card["rows"], note=card["note"])
        card["published"] = publish(rep, cfg, f"scorecard-{brief.slug}", prefix="Writer ")
    _print(card)
    return 0 if card["all_passed"] else 2


def cmd_internal_links(args) -> int:
    from . import crawler, internal_links
    cfg = _cfg(args)
    end = date.today() - timedelta(days=3)
    rows = _client().gsc_query(cfg.gsc_property, end - timedelta(days=89), end, ["query", "page"])
    pages = crawler.crawl(cfg.site_url, max_pages=args.max_pages, seeds=crawler.sitemap_urls(cfg.site_url)[: args.max_pages])
    sugg = internal_links.suggest(pages, rows)
    inbound = {u: 0 for u, p in pages.items() if p.status == 200}
    for p in pages.values():
        for h, _, _ in p.internal_links:
            if h in inbound:
                inbound[h] += 1
    orphans = [{"url": u, "inbound_links": 0} for u, n in inbound.items() if n == 0 and u != cfg.site_url]
    rep = Report("Internal links", cfg.site_url)
    rep.add("Link suggestions", sugg, note="Mark 'approved' = yes, then ask Claude to apply approved links.")
    rep.add("Orphans", orphans)
    _print({"suggestions": len(sugg), "orphans": len(orphans), **publish(rep, cfg, "internal-links", prefix="Links ")})
    return 0


def cmd_external_links(args) -> int:
    from . import bing, crawler, external_links
    cfg = _cfg(args)
    pages = crawler.crawl(cfg.site_url, max_pages=args.max_pages, seeds=crawler.sitemap_urls(cfg.site_url)[: args.max_pages])
    audit_rows = external_links.outbound_audit(pages, cfg.competitors)
    rep = Report("External links", cfg.site_url)
    rep.add("Outbound audit", audit_rows)
    try:
        links = []
        for lc in bing.link_counts(cfg.site_url)[:50]:
            links += bing.url_links(cfg.site_url, lc["url"])
        prof = external_links.backlink_profile(links)
        rep.add("Referring domains", prof["domains"]).add("Anchors", prof["anchors"])
    except Exception as exc:
        rep.add("Referring domains", [], note=f"Bing Webmaster data unavailable: {exc}")
    prospects = _read_csv(args.prospects) if args.prospects else []
    rep.add("Outreach tracker", external_links.tracker(prospects), columns=external_links.OUTREACH_COLUMNS,
            note="Statuses: " + " > ".join(external_links.OUTREACH_STATUSES))
    _print({"outbound_links": len(audit_rows), **publish(rep, cfg, "external-links", prefix="Ext ")})
    return 0


def cmd_refresh(args) -> int:
    from . import refresh
    cfg = _cfg(args)
    end = date.today() - timedelta(days=3)
    rows = _client().gsc_query(cfg.gsc_property, end - timedelta(days=480), end, ["page", "date"])
    found = refresh.decay(refresh.monthly_series(rows))
    from . import crawler
    for r in found[: args.check]:
        page, _ = crawler.fetch_page(r["page"], cfg.site_url)
        modified = next((str(j.get("dateModified")) for j in page.jsonld if j.get("dateModified")), None)
        r["outdated_signals"] = "; ".join(refresh.outdated_signals(page.title, page.text, modified)) or "none found"
    rep = Report("Content refresh candidates", cfg.site_url).add("Decaying pages", found)
    _print({"candidates": len(found), **publish(rep, cfg, "content-refresh", prefix="Refresh ")})
    return 0


def cmd_monitor(args) -> int:
    from . import crawler, monitor, schema_check
    from .google_api import pagespeed
    cfg = _cfg(args)
    c = _client()
    end = date.today() - timedelta(days=3)
    q = c.gsc_query(cfg.gsc_property, end - timedelta(days=6), end, ["query", "page"])
    snap = {"date": end.isoformat(), "queries": {}, "pages": {}}
    for r in sorted(q, key=lambda r: -r["impressions"]):
        snap["queries"].setdefault(r["query"], {"position": r["position"], "impressions": r["impressions"], "page": r["page"]})
    pages_rows = c.gsc_query(cfg.gsc_property, end - timedelta(days=6), end, ["page"])
    watch = list(dict.fromkeys(cfg.money_pages + [r["page"] for r in sorted(pages_rows, key=lambda r: -r["clicks"])[: args.pages]]))
    clicks = {r["page"]: r["clicks"] for r in pages_rows}
    for url in watch:
        page, _ = crawler.fetch_page(url, cfg.site_url)
        entry = {"status": page.status, "clicks": clicks.get(url, 0),
                 "schema_score": schema_check.check_page(page, cfg.business_type)["score"] if page.text else None}
        try:
            entry["indexed"] = c.gsc_inspect(cfg.gsc_property, url).get("indexStatusResult", {}).get("verdict") == "PASS"
        except Exception:
            pass
        if url in cfg.money_pages[:5]:
            try:
                ps = pagespeed(url)
                entry.update(lcp_ms=ps["lcp_ms"], inp_ms=ps["inp_ms"], cls=ps["cls"])
            except Exception:
                pass
        snap["pages"][url] = entry
    snap_path = Path(".seo-pilot/monitor-snapshot.json")
    prev = monitor.load(snap_path)
    alerts = monitor.compare(prev, snap) if prev else []
    monitor.save(snap, snap_path)
    rep = Report("Weekly alerts", cfg.site_url).add("Alerts", alerts, columns=["severity", "alert", "url", "detail", "action", "status"],
                                                   note="First run saves a baseline." if not prev else f"Compared with {prev.get('date')}")
    result = publish(rep, cfg, "alerts")
    result["emailed"] = monitor.email_summary(alerts, cfg.site_url, cfg.alert_email) if alerts else False
    _print({"alerts": len(alerts), **result})
    return 0


def cmd_scheduled(args) -> int:
    """Entry point for GitHub Actions / scheduled tasks: weekly on Monday, monthly on the 1st."""
    today = date.fromisoformat(args.date) if args.date else date.today()
    ran = []
    if today.weekday() == 0 or args.force in ("weekly", "all"):
        args.kind = "weekly"
        cmd_report(args)
        cmd_monitor(args)
        ran += ["weekly report", "monitor"]
    if today.day == 1 or args.force in ("monthly", "all"):
        args.kind = "monthly"
        cmd_report(args)
        ran.append("monthly report")
    print(json.dumps({"date": today.isoformat(), "ran": ran or ["nothing scheduled today"]}))
    return 0


def cmd_ai_search(args) -> int:
    from urllib.parse import urljoin
    from . import ai_search, crawler, net
    cfg = _cfg(args)
    try:
        robots = net.get(urljoin(cfg.site_url, "/robots.txt")).text
    except Exception:
        robots = ""
    urls = args.url or ([cfg.site_url] + cfg.money_pages)[:10]
    rep = Report("AI search readiness", cfg.site_url)
    rep.add("AI bot access", ai_search.bot_access(robots, cfg.site_url, sorted({"/"} | {crawler.urlparse(u).path or "/" for u in urls})),
            note="Answer crawlers must be allowed for an assistant to cite you. Training crawlers are your choice.")
    page_rows, check_rows = [], []
    for u in urls:
        page, html = crawler.fetch_page(crawler.normalize(u), cfg.site_url)
        r = ai_search.page_readiness(page, html)
        page_rows.append({"url": u, "score": r["score"], "failed": "; ".join(c["check"] for c in r["checks"] if c["result"] == "FAIL")})
        check_rows += [{"url": u, **c} for c in r["checks"]]
    rep.add("Page readiness", page_rows).add("Readiness checks", check_rows)
    prompts = [l.strip() for l in Path(args.prompts).read_text().splitlines() if l.strip()] if args.prompts else []
    rep.add("Prompt tracker", ai_search.prompt_tracker_rows(prompts),
            columns=["prompt", "assistant", "date_checked", "brand_mentioned", "cited_url", "competitors_cited", "notes"],
            note="Check each prompt monthly in each assistant and record whether you are mentioned and cited.")
    _print({"pages": page_rows, **publish(rep, cfg, "ai-search", prefix="AI ")})
    return 0


def cmd_feedback(args) -> int:
    from . import feedback
    body = feedback.issue_body(args.kind, args.summary, {"Details": args.details or ""})
    print(json.dumps({"open_this_link_to_submit": feedback.issue_url(args.kind, args.title, body)}, indent=2))
    return 0


def cmd_indexnow(args) -> int:
    from . import bing
    cfg = _cfg(args)
    from urllib.parse import urlparse
    print(bing.indexnow(urlparse(cfg.site_url).netloc, args.urls))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="seo-pilot")
    p.add_argument("--config", default=str(cfgmod.DEFAULT_PATH))
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor").set_defaults(fn=cmd_doctor)
    s = sub.add_parser("setup"); s.add_argument("--site"); s.add_argument("--profile"); s.set_defaults(fn=cmd_setup)
    s = sub.add_parser("report"); s.add_argument("kind", choices=["weekly", "monthly"]); s.add_argument("--date"); s.set_defaults(fn=cmd_report)
    s = sub.add_parser("audit"); s.add_argument("--max-pages", type=int, default=500); s.add_argument("--psi-pages", type=int, default=5)
    s.add_argument("--render-check", type=int, default=0); s.add_argument("--no-google", action="store_true"); s.set_defaults(fn=cmd_audit)
    s = sub.add_parser("schema"); s.add_argument("--url", action="append"); s.set_defaults(fn=cmd_schema)
    s = sub.add_parser("cannibalization"); s.add_argument("--min-impressions", type=int, default=100); s.set_defaults(fn=cmd_cannibalization)
    s = sub.add_parser("keywords"); s.add_argument("--input"); s.add_argument("--serp", type=int, default=0)
    s.add_argument("--min-impressions", type=int, default=20); s.set_defaults(fn=cmd_keywords)
    s = sub.add_parser("topical"); s.add_argument("--clusters", default=".seo-pilot/clusters.json")
    s.add_argument("--competitor", action="append"); s.add_argument("--max-pages", type=int, default=200); s.set_defaults(fn=cmd_topical)
    s = sub.add_parser("guardrails"); s.add_argument("--article", required=True); s.add_argument("--brief", required=True)
    s.add_argument("--publish", action="store_true"); s.set_defaults(fn=cmd_guardrails)
    s = sub.add_parser("internal-links"); s.add_argument("--max-pages", type=int, default=500); s.set_defaults(fn=cmd_internal_links)
    s = sub.add_parser("external-links"); s.add_argument("--max-pages", type=int, default=300); s.add_argument("--prospects")
    s.set_defaults(fn=cmd_external_links)
    s = sub.add_parser("refresh"); s.add_argument("--check", type=int, default=20); s.set_defaults(fn=cmd_refresh)
    s = sub.add_parser("monitor"); s.add_argument("--pages", type=int, default=50); s.set_defaults(fn=cmd_monitor)
    s = sub.add_parser("scheduled"); s.add_argument("--date"); s.add_argument("--force", choices=["weekly", "monthly", "all"])
    s.add_argument("--pages", type=int, default=50); s.set_defaults(fn=cmd_scheduled)
    s = sub.add_parser("ai-search"); s.add_argument("--url", action="append"); s.add_argument("--prompts")
    s.set_defaults(fn=cmd_ai_search)
    s = sub.add_parser("feedback"); s.add_argument("kind", choices=["feature", "bug", "update", "skill"])
    s.add_argument("--title", required=True); s.add_argument("--summary", required=True); s.add_argument("--details")
    s.set_defaults(fn=cmd_feedback)
    s = sub.add_parser("indexnow"); s.add_argument("urls", nargs="+"); s.set_defaults(fn=cmd_indexnow)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.fn(args) or 0
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
