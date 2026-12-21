from seo_pilot import clustering, topical, textsim


def test_intent():
    assert clustering.intent("buy running shoes") == "transactional"
    assert clustering.intent("best running shoes") == "commercial"
    assert clustering.intent("how to clean running shoes") == "informational"
    assert clustering.intent("acme login") == "navigational"
    assert clustering.intent("drain cleaning") == "unclear"


def test_cluster_semantic_and_serp():
    kws = [
        {"keyword": "drain cleaning service", "volume": 500},
        {"keyword": "drain cleaning services near", "volume": 100},
        {"keyword": "how to unclog a toilet", "volume": 800, "serp": list("abcdefghij")},
        {"keyword": "unblock toilet how to", "volume": 200, "serp": list("abcdexyzuv")},
        {"keyword": "how to unblock toilet without plunger", "volume": 90, "serp": list("klmnopqrst")},
    ]
    out = clustering.cluster(kws)
    cid = {k["keyword"]: k["cluster_id"] for k in out}
    assert cid["drain cleaning service"] == cid["drain cleaning services near"]
    assert cid["how to unclog a toilet"] == cid["unblock toilet how to"]           # 5 shared SERP URLs
    assert cid["how to unblock toilet without plunger"] != cid["how to unclog a toilet"]  # SERPs differ
    sheet = clustering.cluster_sheet(out, {"https://e.com/drain-cleaning/": "Drain cleaning service"})
    top = {r["primary_keyword"]: r for r in sheet}
    assert top["drain cleaning service"]["target_page"] == "https://e.com/drain-cleaning/"
    assert top["how to unclog a toilet"]["target_page"] == "NEW PAGE"


def test_cluster_scales():
    kws = [{"keyword": f"plumber in city{i} emergency", "volume": i} for i in range(3000)]
    out = clustering.cluster(kws)
    assert len(out) == 3000


def test_topical_coverage_and_missing():
    clusters = [{"cluster_id": 1, "primary_keyword": "drain cleaning", "supporting_keywords": "blocked drain", "total_demand": 100},
                {"cluster_id": 2, "primary_keyword": "water heater repair", "supporting_keywords": "boiler fix", "total_demand": 50},
                {"cluster_id": 3, "primary_keyword": "drain cleaning cost", "supporting_keywords": "", "total_demand": 20}]
    pillars = topical.assign_pillars(clusters)
    assert {p["role"] for p in pillars} == {"pillar", "cluster"}
    res = topical.coverage(pillars, {"/drains": "drain cleaning blocked drain service"},
                           {"rival.com": {"/heater": "water heater repair boiler fix", "/drain": "drain cleaning blocked drain"}})
    assert res["coverage_pct"]["you"] < res["coverage_pct"]["rival.com"]
    missing = topical.missing_pages(res["rows"])
    assert any(m["page_to_create"] == "water heater repair" for m in missing)


def test_textsim():
    assert textsim.similarity("drain cleaning service", "drain cleaning services") > 0.8
    assert textsim.similarity("drain cleaning", "birthday cake") == 0
    assert textsim.overlap("one two three four five six", "zero one two three four five") > 0
