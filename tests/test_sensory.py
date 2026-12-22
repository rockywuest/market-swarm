import csv
import json
from pathlib import Path
import subprocess
import sys

import pytest

from market_swarm.sensory import HEADER, analyze, interpret_interval, prepare

BASE = Path(__file__).resolve().parents[1]
DEMO = BASE / "examples/sensory/plan-demo.json"


def init(tmp_path, slots=36, kind="synthetic_demo"):
    plan = json.loads(DEMO.read_text())
    plan.update(slots=slots, data_kind=kind)
    source = tmp_path / "source.json"
    source.write_text(json.dumps(plan))
    kit = tmp_path / "kit"
    receipt = prepare(source, kit)
    return kit, receipt


def scores(kit, limit=None, reverse_first=False, zero=False):
    with (kit / "field/serving-schedule.csv").open() as stream:
        orders = list(csv.DictReader(stream))
    with (kit / "staff-only/code-key.csv").open() as stream:
        code = {r["blind_code"]: r["product_id"] for r in csv.DictReader(stream)}
    receipt = (kit / "receipt.txt").read_text().strip()
    out = kit / "scores.csv"
    with out.open("w") as stream:
        writer = csv.writer(stream)
        writer.writerow(HEADER)
        for i, row in enumerate(orders[:limit]):
            sequence = [row[k] for k in ("first", "second", "third")]
            if i == 0 and reverse_first:
                sequence.reverse()
            vals = {"reference": 4, "beere_kuerbiskern": 6 + i % 2, "honig": 5 + i % 2}
            if zero:
                vals = dict.fromkeys(vals, 5)
            writer.writerow(
                [receipt, row["participant_id"], "tasted"]
                + sequence
                + [vals[code[c]] for c in sequence]
            )
    return out


def evaluate(kit, receipt, responses):
    return analyze(kit / "staff-only/frozen.json", receipt, responses, kit / "result.json")


def test_six_orders_in_each_randomized_block(tmp_path):
    kit, _ = init(tmp_path)
    with (kit / "field/serving-schedule.csv").open() as stream:
        schedule = list(csv.DictReader(stream))
    all_orders = set()
    for i in range(0, len(schedule), 6):
        actual = {tuple(r[k] for k in ("first", "second", "third")) for r in schedule[i : i + 6]}
        assert len(actual) == 6
        assert not all_orders or actual == all_orders
        all_orders = actual
    assert "beere_kuerbiskern" not in (kit / "field/questionnaire.md").read_text()
    assert "reference" not in (kit / "field/serving-schedule.csv").read_text()


@pytest.mark.parametrize(
    ("objective", "interval", "decision", "advance"),
    [
        ("noninferiority", [-0.2, 0.8], "noninferiority_established_not_equivalence", True),
        ("noninferiority", [-0.5, 0.8], "inconclusive", False),
        ("noninferiority", [-0.9, -0.6], "below_reference_by_margin", False),
        ("superiority", [-0.2, 0.4], "advantage_below_superiority_margin", False),
        ("superiority", [-0.2, 0.5], "inconclusive", False),
        ("superiority", [0.5, 0.8], "inconclusive", False),
        ("superiority", [0.51, 0.8], "above_reference_by_margin", True),
    ],
)
def test_interval_decisions(objective, interval, decision, advance):
    assert interpret_interval(interval, 0.5, objective) == (decision, advance)


def test_tampering_invalidates_freeze(tmp_path):
    kit, receipt = init(tmp_path)
    freeze = kit / "staff-only/frozen.json"
    freeze.write_bytes(freeze.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="receipt"):
        evaluate(kit, receipt, scores(kit))


def test_zero_variability_and_missing_outcomes(tmp_path):
    kit, receipt = init(tmp_path, kind="field")
    report = evaluate(kit, receipt, scores(kit, zero=True))
    assert report["eligible_for_follow_up"] == []
    assert report["contrasts"][0]["adjusted_ci"] is None
    assert "zero_variability_unreliable_interval" in report["contrasts"][0]["reasons"]


def test_tasted_is_not_coverage_denominator_even_with_six_balanced_orders(tmp_path):
    kit, receipt = init(tmp_path, slots=600, kind="field")
    report = evaluate(kit, receipt, scores(kit, limit=30))
    assert report["rows_by_status"] == {"tasted": 30, "not_returned": 570}
    assert report["eligible_for_follow_up"] == []
    reason = report["contrasts"][0]["reasons"]
    assert "low_coverage_among_scheduled" in reason
    assert "low_coverage_in_at_least_one_serving_order" in reason


def test_order_deviation_audited_before_outcomes(tmp_path):
    pytest.importorskip("scipy")
    kit, receipt = init(tmp_path, kind="field")
    report = evaluate(kit, receipt, scores(kit, reverse_first=True))
    assert report["wrong_order_excluded"] == 1
    assert sum(report["actually_served_orders"].values()) == 36
    assert report["contrasts"][0]["matched_n"] == 35
    assert report["contrasts"][0]["adjusted_ci"]
    assert set(report["eligible_for_follow_up"]) == {"beere_kuerbiskern", "honig"}


def test_cli_synthetic_never_gets_a_field_recommendation(tmp_path):
    pytest.importorskip("scipy")
    kit, receipt = init(tmp_path)
    paths = [tmp_path / "report.json", tmp_path / "summary.md"]
    args = [
        sys.executable,
        "-m",
        "market_swarm",
        "sensory",
        "analyze",
        "--frozen",
        str(kit / "staff-only/frozen.json"),
        "--receipt",
        receipt,
        "--responses",
        str(scores(kit)),
        "--output",
        str(paths[0]),
        "--summary",
        str(paths[1]),
    ]
    proc = subprocess.run(args, cwd=BASE, capture_output=True, check=False)
    assert proc.returncode == 0, proc.stderr
    report = json.loads(paths[0].read_text())
    assert report["contrasts"][0]["matched_n"] == 36
    assert report["eligible_for_follow_up"] == []
    assert "Keine Teilnehmerdaten" in paths[1].read_text()
    assert subprocess.run(args, cwd=BASE, capture_output=True, check=False).returncode == 2
