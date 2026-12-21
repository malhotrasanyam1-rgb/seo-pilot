from openpyxl import load_workbook

from seo_pilot.outputs import Report, publish, write_excel, write_sheets


class FakeSheets:
    def __init__(self):
        self.written, self.batches = {}, []

    def sheets_meta(self, sid):
        return {"sheets": [{"properties": {"title": "Summary", "sheetId": 1}}]}

    def sheets_batch_update(self, sid, reqs):
        self.batches.append(reqs)
        return {"replies": [{"addSheet": {"properties": {"title": r["addSheet"]["properties"]["title"], "sheetId": 10 + i}}}
                            for i, r in enumerate(reqs) if "addSheet" in r]}

    def sheets_write(self, sid, tab, values):
        self.written[tab] = values


def _report():
    r = Report("Test", "https://example.com/")
    r.add("Summary", [{"metric": "Clicks", "this_period": 10, "change_pct": 0.5}], note="period note")
    r.add("Queries", [{"query": "a", "ctr": 0.1, "position": 3.33, "tags": ["x", "y"]}])
    return r


def test_excel_and_sheets_same_layout(tmp_path):
    rep = _report()
    path = write_excel(rep, tmp_path / "r.xlsx")
    wb = load_workbook(path)
    assert wb.sheetnames == ["Summary", "Queries", "About"]
    ws = wb["Queries"]
    assert [c.value for c in ws[1]] == ["Query", "CTR", "Position", "Tags"]
    assert ws["B2"].number_format == "0.00%"
    assert ws["D2"].value == "x, y"
    fake = FakeSheets()
    names = write_sheets(rep, fake, "sid")
    assert names == ["Summary", "Queries"]
    assert fake.written["Queries"][0] == [c.value for c in ws[1]]
    assert fake.written["Summary"][0] == ["period note"]
    assert any("addSheet" in r for r in fake.batches[0])


def test_publish_excel_only_without_sheet(cfg):
    res = publish(_report(), cfg, "t")
    assert res["excel"].endswith(".xlsx") and res["sheets"] is None and "Excel only" in res["sheets_error"]


def test_publish_keeps_excel_when_sheets_fail(cfg):
    cfg.spreadsheet_id = "sid"

    class Broken(FakeSheets):
        def sheets_meta(self, sid):
            raise RuntimeError("403")
    res = publish(_report(), cfg, "t", client=Broken())
    assert res["excel"] and "403" in res["sheets_error"]


def test_tab_name_limit():
    import pytest
    with pytest.raises(ValueError):
        Report("x", "y").add("x" * 32, [])
