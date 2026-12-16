import json
from datetime import date
from pathlib import Path

import pytest

from app.engine import registry
from src.intelligence import analyze, live, read_csv, review_queue

root = Path("docs/evidence")
data = (root / "history.csv").read_bytes()
end = date(2026, 5, 30)


def test_history():
    rows = read_csv(data)
    report = analyze(rows, registry(), end)
    assert dict(report, queue=review_queue(report)) == json.loads(
        (root / "history.json").read_text()
    )
    assert report["totals"] == dict(
        tickets=17, minutes=230, reopened=1, failed=1, clean_auto=7
    )
    assert "Duplicate report rows" not in json.dumps(report)
    assert report["groups"][0]["action"] == "Propose offline review"
    assert [r["owner"] for r in review_queue(report)] == ["Offline factory"] + [
        "Service owner"
    ] * 3
    assert report["groups"][1]["action"] == "Investigate outcomes"
    assert report["groups"][-1]["action"] == "Investigate recurring cause"
    assert (
        analyze(rows, {"report": {}}, end)["groups"][0]["action"] == "Review adoption"
    )
    assert analyze(rows, {}, end, 1)["excluded"] == len(rows) - 1
    assert (
        analyze(
            [rows[0].model_copy(update={"service": "Other"})], {}, date(2026, 4, 30)
        )["groups"][0]["coverage"]
        == "Review scope"
    )
    assert (
        live(
            [
                dict(
                    intent="report",
                    events=[dict(decision="RESTORE")],
                    verified=False,
                    status="Exception",
                )
            ]
        )[0]["restores"]
        == 1
    )


@pytest.mark.parametrize(
    "bad",
    [
        data + data.splitlines(True)[1],
        data.replace(b",35,", b",-1,"),
        data.replace(b"manual", b"invalid"),
        data.replace(b"summary", b"private"),
    ],
)
def test_history_rejects_bad_inputs(bad):
    with pytest.raises(ValueError):
        read_csv(bad)
