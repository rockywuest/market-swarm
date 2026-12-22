"""Private, local sensory-test planning and paired analysis."""

import argparse
from collections import Counter
import csv
from hashlib import sha256
from itertools import permutations
import json
from math import sqrt
from pathlib import Path
import random
import secrets
from statistics import mean, stdev
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

VERSION = "sensory-v1"
ORDERS = tuple(permutations(range(3)))
CONFIDENCE = 0.95
MIN_COVERAGE = 0.8
MIN_SEQUENCE_COVERAGE = 2 / 3
HEADER = (
    "receipt",
    "participant_id",
    "status",
    "served_1",
    "served_2",
    "served_3",
    "score_1",
    "score_2",
    "score_3",
)
ID = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9_-]{0,31}$")]


class Plan(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    schema_version: Literal["sensory-v1"]
    study_id: ID
    data_kind: Literal["synthetic_demo", "field"]
    product_ids: list[ID] = Field(min_length=3, max_length=3)
    reference_id: ID
    candidate_ids: list[ID] = Field(min_length=1, max_length=2)
    slots: int = Field(ge=36, le=600, multiple_of=6)
    min_pairs: int = Field(ge=30, le=600)
    margin_points: float = Field(gt=0, le=4, allow_inf_nan=False)
    objective: Literal["superiority", "noninferiority"]
    score_scale: Literal["overall_liking_1_to_9"]

    @model_validator(mode="after")
    def consistent(self):
        if len(set(self.product_ids)) != 3 or self.reference_id not in self.product_ids:
            raise ValueError("Supply three distinct product IDs including the reference.")
        if len(set(self.candidate_ids)) != len(self.candidate_ids) or not set(
            self.candidate_ids
        ).issubset(set(self.product_ids) - {self.reference_id}):
            raise ValueError("Candidates must be distinct non-reference product IDs.")
        if self.min_pairs > self.slots:
            raise ValueError("Minimum matched pairs cannot exceed the scheduled slots.")
        return self


def json_bytes(data: object) -> bytes:
    return (json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()


def fingerprint(raw: bytes) -> str:
    return sha256(raw).hexdigest()


def assignments(plan: Plan, seed: int) -> list[tuple[str, tuple[int, ...]]]:
    rng = random.Random(seed)
    result = []
    for block in range(plan.slots // 6):
        group = list(ORDERS)
        rng.shuffle(group)
        result.extend((f"P{block * 6 + i + 1:03d}", order) for i, order in enumerate(group))
    return result


def code_map(plan: Plan, seed: int) -> dict[str, str]:
    rng = random.Random(seed)
    return dict(zip(plan.product_ids, map(str, rng.sample(range(100, 1000), 3)), strict=True))


def write_csv(path: Path, header: tuple, rows) -> None:
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


QUESTIONNAIRE = """# Blindverkostung: Kurzfragebogen

Bitte nur die zufälligen dreistelligen Codes und Ihre Teilnehmer-ID eintragen.
Probieren Sie die Proben in der von der Testleitung angegebenen Reihenfolge.
Zwischen den Proben Wasser trinken; bewerten Sie jede Probe direkt und unabhängig.
Bitte nicht mit anderen Teilnehmenden über die Proben sprechen.

**Frage für jede Probe:** Wie gut gefällt Ihnen diese Probe insgesamt?
1 = gefällt mir überhaupt nicht; 5 = weder gut noch schlecht; 9 = gefällt mir außerordentlich.
Bitte eine ganze Zahl von 1 bis 9 wählen. Nicht probierte Proben nicht bewerten.

Teilnehmer-ID: __________

| Position | Aufgedruckter Probencode | Gesamtgefallen (1 bis 9) |
| --- | --- | --- |
| 1 | __________ | __________ |
| 2 | __________ | __________ |
| 3 | __________ | __________ |
"""


def prepare(plan_path: Path, output: Path) -> str:
    plan = Plan.model_validate_json(plan_path.read_bytes())
    # No published seeds or identities in materials supplied to testers.
    assignment_seed, code_seed = secrets.randbits(64), secrets.randbits(64)
    frozen = json_bytes(
        {
            "plan": plan.model_dump(),
            "assignment_seed": assignment_seed,
            "code_seed": code_seed,
        }
    )
    receipt = fingerprint(frozen)
    output.mkdir()
    staff = output / "staff-only"
    field = output / "field"
    staff.mkdir(mode=0o700)
    field.mkdir()
    (staff / "frozen.json").write_bytes(frozen)
    codes = code_map(plan, code_seed)
    write_csv(
        staff / "code-key.csv",
        ("product_id", "blind_code"),
        ((product, codes[product]) for product in plan.product_ids),
    )
    schedule = assignments(plan, assignment_seed)
    write_csv(
        field / "serving-schedule.csv",
        ("participant_id", "first", "second", "third"),
        ((pid, *(codes[plan.product_ids[i]] for i in order)) for pid, order in schedule),
    )
    write_csv(field / "responses.csv", HEADER, ((receipt, pid, *("",) * 7) for pid, _ in schedule))
    warning = "# Nur synthetische Übung. Nicht im Feld verwenden.\n\n"
    if plan.data_kind != "synthetic_demo":
        warning = ""
    (field / "questionnaire.md").write_text(warning + QUESTIONNAIRE, encoding="utf-8")
    (output / "receipt.txt").write_text(receipt + "\n", encoding="utf-8")
    return receipt


def read_rows(path: Path, receipt: str, assigned: dict, valid_codes: set[str]) -> dict[str, dict]:
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != HEADER:
            raise ValueError("Response CSV columns do not match the prepared template.")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError("Malformed response CSV row.")
            pid = row["participant_id"]
            if row["receipt"] != receipt or pid not in assigned or pid in rows:
                raise ValueError("Receipt mismatch, unknown participant ID or duplicate response.")
            rows[pid] = row
            status = row["status"]
            codes = tuple(row[f"served_{i}"] for i in (1, 2, 3))
            scores = tuple(row[f"score_{i}"] for i in (1, 2, 3))
            if status in {"", "absent", "withdrawn", "ineligible"}:
                if any(codes) or any(scores):
                    raise ValueError(
                        "Blank, absent, withdrawn or ineligible rows must have no codes or scores."
                    )
            elif status == "tasted":
                if set(codes) != valid_codes:
                    raise ValueError(
                        "A tasted row needs the actual order of all three known codes."
                    )
                if any(score not in {"", *(str(x) for x in range(1, 10))} for score in scores):
                    raise ValueError("Scores must be whole integers 1–9 or an empty cell.")
            else:
                raise ValueError("Unknown row status.")
    return rows


def interpret_interval(interval: list[float], margin: float, objective: str) -> tuple[str, bool]:
    low, high = interval
    if low > margin:
        return "above_reference_by_margin", True
    if high < -margin:
        return "below_reference_by_margin", False
    if objective == "noninferiority":
        if low > -margin:
            return "noninferiority_established_not_equivalence", True
    elif high < margin:
        return "advantage_below_superiority_margin", False
    return "inconclusive", False


def analyze(frozen_path: Path, receipt: str, responses: Path, output: Path) -> dict:
    raw = frozen_path.read_bytes()
    if fingerprint(raw) != receipt:
        raise ValueError("Frozen plan does not match the separately saved receipt.")
    frozen = json.loads(raw)
    if set(frozen) != {"plan", "assignment_seed", "code_seed"}:
        raise ValueError("Unrecognized freeze format.")
    plan = Plan.model_validate(frozen["plan"])
    codes = code_map(plan, frozen["code_seed"])
    assigned = {
        pid: tuple(codes[plan.product_ids[i]] for i in order)
        for pid, order in assignments(plan, frozen["assignment_seed"])
    }
    rows = read_rows(responses, receipt, assigned, set(codes.values()))
    status = Counter()
    assigned_orders = Counter(assigned.values())
    actual_orders = Counter()
    deviations = 0
    values: dict[str, list[float]] = {candidate: [] for candidate in plan.candidate_ids}
    covered: dict[str, Counter] = {candidate: Counter() for candidate in plan.candidate_ids}
    correct_order = 0
    for pid, expected in assigned.items():
        row = rows.get(pid)
        if row is None or not row["status"]:
            status["not_returned"] += 1
            continue
        status[row["status"]] += 1
        if row["status"] != "tasted":
            continue
        order = tuple(row[f"served_{i}"] for i in (1, 2, 3))
        actual_orders[order] += 1  # Includes missing scores and deviations.
        if order != expected:
            deviations += 1
            continue
        correct_order += 1
        by_code = {c: row[f"score_{i}"] for i, c in enumerate(order, 1)}
        ref = by_code[codes[plan.reference_id]]
        for candidate in plan.candidate_ids:
            score = by_code[codes[candidate]]
            if ref and score:
                values[candidate].append(int(score) - int(ref))
                covered[candidate][order] += 1
    contrasts = []
    for candidate, differences in values.items():
        n = len(differences)
        estimate = mean(differences) if n else None
        reasons = []
        if n < plan.min_pairs:
            reasons.append("below_prespecified_minimum")
        if n < MIN_COVERAGE * plan.slots:
            reasons.append("low_coverage_among_scheduled")
        if any(
            covered[candidate][order] < MIN_SEQUENCE_COVERAGE * total
            for order, total in assigned_orders.items()
        ):
            reasons.append("low_coverage_in_at_least_one_serving_order")
        if n >= 2 and stdev(differences) == 0:
            reasons.append("zero_variability_unreliable_interval")
        interval = None
        finding = "inconclusive"
        clears_objective = False
        if not reasons:
            try:
                from scipy.stats import t
            except ImportError as exc:
                raise ValueError('Paired inference requires pip install -e ".[sensory]".') from exc
            critical = float(t.ppf(1 - (1 - CONFIDENCE) / (2 * len(values)), n - 1))
            radius = critical * stdev(differences) / sqrt(n)
            interval = [estimate - radius, estimate + radius]
            finding, clears_objective = interpret_interval(
                interval, plan.margin_points, plan.objective
            )
        contrasts.append(
            {
                "candidate_id": candidate,
                "reference_id": plan.reference_id,
                "matched_n": n,
                "missing_scores_in_correct_order": correct_order - n,
                "mean_difference_points": estimate,
                "adjusted_ci": interval,
                "finding": finding,
                "reasons": reasons,
                "clears_objective": clears_objective,
                "paired_by_serving_order": {
                    "-".join(k): covered[candidate][k] for k in assigned_orders
                },
            }
        )
    advances = [item["candidate_id"] for item in contrasts if item["clears_objective"]]
    report = {
        "schema_version": VERSION,
        "study_id": plan.study_id,
        "receipt": receipt,
        "data_kind": plan.data_kind,
        "data_description": (
            "SYNTHETIC DEMO: artificial responses, no human result. Never use as market evidence."
            if plan.data_kind == "synthetic_demo"
            else "Analysis of supplied notices and scores; collection and eligibility are not verified."
        ),
        "scheduled_slots": plan.slots,
        "rows_by_status": dict(status),
        "assigned_orders": {"-".join(k): n for k, n in assigned_orders.items()},
        "actually_served_orders": {"-".join(k): actual_orders[k] for k in assigned_orders},
        "wrong_order_excluded": deviations,
        "correct_order_tasted": correct_order,
        "method": "two-sided paired t interval, Bonferroni-adjusted across planned contrasts",
        "nominal_family_confidence": CONFIDENCE,
        "minimum_per_contrast": plan.min_pairs,
        "min_coverage_among_scheduled": MIN_COVERAGE,
        "min_coverage_each_serving_order": MIN_SEQUENCE_COVERAGE,
        "margin_points": plan.margin_points,
        "objective": plan.objective,
        "contrasts": contrasts,
        "eligible_for_follow_up": advances if plan.data_kind == "field" else [],
        "decision": (
            "synthetic_no_recommendation"
            if plan.data_kind == "synthetic_demo"
            else "follow_up_candidates_not_ranked"
            if advances
            else "no_candidate_cleared_objective"
        ),
        "limitations": (
            "Estimates cover eligible, correct-order participants with both scores. Observations must be independent across participants. The paired t interval is "
            "approximate. Missing or deviating observations can bias complete pairs. "
            "These are sensory preferences only, not purchase or sales forecasts."
        ),
    }
    with output.open("xb") as stream:
        stream.write(json_bytes(report))
    return report


def markdown_report(report: dict) -> str:
    """Summarize the audit report without extrapolating to purchases."""
    demo = report["data_kind"] == "synthetic_demo"
    lines = [
        f"# Blindverkostung: {report['study_id']}",
        "",
        "**Synthetische Übung. Keine Teilnehmerdaten, keine Feldempfehlung.**"
        if demo
        else "**Interne Sensorik-Auswertung der eingereichten Daten. Durchführung nicht verifiziert.**",
        "",
        f"{report['scheduled_slots']} Plätze, {report['rows_by_status'].get('tasted', 0)} verkostet, "
        f"{report['wrong_order_excluded']} wegen anderer Reihenfolge ausgeschlossen.",
    ]
    go = report["eligible_for_follow_up"]
    if not demo:
        lines += [
            f"Für weitere Prüfung: {', '.join(go)}. Keine Rangfolge zwischen Kandidaten."
            if go
            else "Keine Variante erfüllt im Test das vorab festgelegte Kriterium."
        ]
    names = {
        "above_reference_by_margin": "Praxisrelevanter Vorteil",
        "below_reference_by_margin": "Praxisrelevante Unterlegenheit",
        "noninferiority_established_not_equivalence": "Nichtunterlegenheit belegt (keine Gleichwertigkeit)",
        "advantage_below_superiority_margin": "Vorteil unter der festgelegten Mindestschwelle",
        "inconclusive": "Offen",
    }
    diagnostics = {
        "low_coverage_among_scheduled": "zu wenige geplante Plätze mit Bewertungspaar",
        "low_coverage_in_at_least_one_serving_order": "unzureichende Paare in mindestens einer Reihenfolge",
        "below_prespecified_minimum": "Mindestzahl nicht erreicht",
        "zero_variability_unreliable_interval": "keine Streuung für belastbares t-Intervall",
    }

    def fmt(value):
        return f"{value:+.2f}".replace(".", ",") if value is not None else "–"

    objective = {"superiority": "Überlegenheit", "noninferiority": "Nichtunterlegenheit"}
    lines += [
        "",
        f"Vorab festgelegt: **{objective[report['objective']]}**, Marge "
        f"{fmt(report['margin_points']).lstrip('+')} Punkte auf der 1–9-Skala.",
        "",
        "| Vergleich | Paare | Δ Punkte | Simultanes 95%-Intervall | Ergebnis |",
        "| --- | ---: | ---: | --- | --- |",
    ]
    for row in report["contrasts"]:
        bounds = " bis ".join(map(fmt, row["adjusted_ci"])) if row["adjusted_ci"] else "–"
        note = "; ".join(diagnostics[r] for r in row["reasons"])
        finding = names[row["finding"]] + (f": {note}" if note else "")
        lines += [
            f"| {row['candidate_id']} − {row['reference_id']} | {row['matched_n']} | "
            f"{fmt(row['mean_difference_points'])} | {bounds} | {finding} |"
        ]
    lines += [
        "",
        "Δ = Kandidat minus Referenz bei denselben Personen. Zweiseitiges gepaartes "
        "t-Intervall, über die vorab festgelegten Vergleiche korrigiert.",
        "Gates: mindestens 80 % aller geplanten Plätze und zwei Drittel jeder Reihenfolge "
        "als gültige Paare. Das sind interne Schwellen, keine Branchenstandards. "
        "Fehlende Paare können verzerren. Keine Kaufquote oder Absatzprognose.",
        "",
        f"Planquittung: `{report['receipt']}`",
        "",
    ]
    return "\n".join(lines)


def add_parser(subparsers) -> None:
    cmd = subparsers.add_parser(
        "sensory", help="Plan and analyze a private blind sensory comparison"
    )
    subs = cmd.add_subparsers(dest="sensory_command", required=True)
    prep = subs.add_parser("prepare")
    prep.add_argument("--plan", type=Path, required=True)
    prep.add_argument("--output", type=Path, required=True)
    read = subs.add_parser("analyze")
    read.add_argument("--frozen", type=Path, required=True)
    read.add_argument("--receipt", required=True)
    read.add_argument("--responses", type=Path, required=True)
    read.add_argument("--output", type=Path, required=True)
    read.add_argument("--summary", type=Path)


def handle(args, parser: argparse.ArgumentParser) -> None:
    try:
        if args.sensory_command == "prepare":
            receipt = prepare(args.plan, args.output)
            print(f"Record this receipt independently before collection: {receipt}")
        else:
            if args.summary and (
                args.summary.exists() or args.summary.resolve() == args.output.resolve()
            ):
                raise ValueError("Choose a new, distinct summary path.")
            report = analyze(args.frozen, args.receipt, args.responses, args.output)
            if args.summary:
                with args.summary.open("x", encoding="utf-8") as file:
                    file.write(markdown_report(report))
            print("Private analysis written; consult the uncertainty and exclusion fields.")
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.exit(2, f"Sensory study not processed: {exc}\n")
