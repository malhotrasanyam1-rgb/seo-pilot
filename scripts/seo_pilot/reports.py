"""Weekly and monthly performance reports from Search Console + GA4 -> Sheets + Excel."""
from __future__ import annotations

from datetime import date

from . import metrics, periods
from .outputs import Report, publish

GA4_METRICS = ["sessions", "engagedSessions", "keyEvents", "totalUsers"]


def _summary_rows(cur: dict, prev: dict, yoy: dict, ga: dict) -> list[dict]:
    rows = []
    for name in ("clicks", "impressions", "ctr", "position"):
        rows.append({
            "metric": name.upper() if name == "ctr" else name.capitalize(),
            "this_period": round(cur[name], 4) if isinstance(cur[name], float) else cur[name],
            "previous_period": round(prev[name], 4) if isinstance(prev[name], float) else prev[name],
            "change_pct": metrics.pct_change(cur[name], prev[name]),
            "last_year": round(yoy[name], 4) if isinstance(yoy[name], float) else yoy[name],
            "yoy_change_pct": metrics.pct_change(cur[name], yoy[name]),
        })
    for name, label in (("sessions", "Organic sessions"), ("keyEvents", "Organic conversions"),
                        ("ai_sessions", "AI assistant sessions")):
        if name in ga.get("cur", {}):
            c, p, y = ga["cur"][name], ga["prev"].get(name, 0), ga["yoy"].get(name, 0)
            rows.append({"metric": label, "this_period": c, "previous_period": p,
                         "change_pct": metrics.pct_change(c, p), "last_year": y,
                         "yoy_change_pct": metrics.pct_change(c, y)})
    return rows


def build(kind: str, windows, gsc: dict, ga: dict | None, site: str) -> Report:
    """gsc: {'cur'|'prev'|'yoy': {'query': rows, 'page': rows}}; ga: {'cur'|'prev'|'yoy': rows} by channel/source."""
    cur_w, prev_w, yoy_w = windows
    t_cur = metrics.totals(gsc["cur"]["page"])
    t_prev = metrics.totals(gsc["prev"]["page"])
    t_yoy = metrics.totals(gsc["yoy"]["page"])

    ga_summary: dict = {"cur": {}, "prev": {}, "yoy": {}}
    ga_rows: list[dict] = []
    ai_rows: list[dict] = []
    if ga:
        for k in ("cur", "prev", "yoy"):
            organic = [r for r in ga.get(k, []) if r.get("sessionDefaultChannelGroup") == "Organic Search"]
            ga_summary[k] = {
                "sessions": int(sum(r.get("sessions", 0) for r in organic)),
                "keyEvents": int(sum(r.get("keyEvents", 0) for r in organic)),
                "ai_sessions": int(sum(r["sessions"] for r in metrics.ai_traffic(ga.get(k, [])))),
            }
        ga_rows = _ga_by_channel(ga["cur"], ga.get("prev", []))
        cur_ai = {r["platform"]: r for r in metrics.ai_traffic(ga["cur"])}
        prev_ai = {r["platform"]: r for r in metrics.ai_traffic(ga.get("prev", []))}
        for name in sorted(set(cur_ai) | set(prev_ai)):
            c, p = cur_ai.get(name, {}), prev_ai.get(name, {})
            ai_rows.append({"platform": name, "sessions": c.get("sessions", 0), "sessions_prev": p.get("sessions", 0),
                            "change_pct": metrics.pct_change(c.get("sessions", 0), p.get("sessions", 0)),
                            "engaged_sessions": c.get("engaged_sessions", 0), "conversions": c.get("conversions", 0)})

    queries = metrics.compare(gsc["cur"]["query"], gsc["prev"]["query"], "query")
    pages = metrics.compare(gsc["cur"]["page"], gsc["prev"]["page"], "page")
    gl = metrics.gainers_losers(queries, "query") + metrics.gainers_losers(pages, "page")
    newlost = metrics.new_and_lost(queries)

    title = f"{kind.capitalize()} SEO report"
    rep = Report(title=title, site=site)
    note = f"{cur_w.label()} vs {prev_w.label()} (previous) and {yoy_w.label()} (last year)"
    rep.add("Summary", _summary_rows(t_cur, t_prev, t_yoy, ga_summary), note=note)
    rep.add("Queries", [r for r in queries if r["status"] != "lost"][:1000])
    rep.add("Pages", [r for r in pages if r["status"] != "lost"][:1000])
    rep.add("Gainers-Losers", gl)
    rep.add("New-Lost Keywords", newlost)
    rep.add("GA4", ga_rows, note="" if ga else "GA4 not connected: add ga4_property_id in setup.")
    rep.add("AI traffic", ai_rows, columns=["platform", "sessions", "sessions_prev", "change_pct", "engaged_sessions", "conversions"],
            note="Sessions referred by AI assistants (GA4 session source).")
    return rep


def _ga_by_channel(cur: list[dict], prev: list[dict]) -> list[dict]:
    def agg(rows):
        out: dict[str, dict] = {}
        for r in rows:
            ch = r.get("sessionDefaultChannelGroup", "(other)")
            a = out.setdefault(ch, {m: 0.0 for m in GA4_METRICS})
            for m in GA4_METRICS:
                a[m] += r.get(m, 0) or 0
        return out
    c, p = agg(cur), agg(prev)
    rows = []
    for ch in sorted(set(c) | set(p), key=lambda k: -c.get(k, {}).get("sessions", 0)):
        cc, pp = c.get(ch, {}), p.get(ch, {})
        rows.append({"channel": ch, "sessions": int(cc.get("sessions", 0)), "sessions_prev": int(pp.get("sessions", 0)),
                     "change_pct": metrics.pct_change(cc.get("sessions", 0), pp.get("sessions", 0)),
                     "engaged_sessions": int(cc.get("engagedSessions", 0)), "conversions": int(cc.get("keyEvents", 0)),
                     "users": int(cc.get("totalUsers", 0))})
    return rows


def fetch_and_run(cfg, kind: str, today: date | None = None, client=None) -> dict:
    from .google_api import GoogleClient
    client = client or GoogleClient()
    today = today or date.today()
    windows = periods.for_kind(kind, today)
    gsc = {}
    for label, w in zip(("cur", "prev", "yoy"), windows):
        gsc[label] = {d: client.gsc_query(cfg.gsc_property, w.start, w.end, [d], max_rows=50000) for d in ("query", "page")}
    ga = None
    if cfg.ga4_property_id:
        ga = {label: client.ga4_report(cfg.ga4_property_id, w.start, w.end,
                                       ["sessionDefaultChannelGroup", "sessionSource"], GA4_METRICS)
              for label, w in zip(("cur", "prev", "yoy"), windows)}
    rep = build(kind, windows, gsc, ga, cfg.site_url)
    return publish(rep, cfg, f"{kind}-report", client=client, prefix=f"{kind.capitalize()} ")
