"""Generate explicitly synthetic test scores; refuses a field freeze."""

import csv
import json
from pathlib import Path
import sys

kit = Path(sys.argv[1])
frozen = json.loads((kit / "staff-only/frozen.json").read_text())
if frozen["plan"]["data_kind"] != "synthetic_demo":
    raise SystemExit("Synthetic filling is forbidden for field studies.")
with (kit / "staff-only/code-key.csv").open(newline="") as stream:
    keys = {r["blind_code"]: r["product_id"] for r in csv.DictReader(stream)}
with (kit / "field/serving-schedule.csv").open(newline="") as stream:
    actual = list(csv.DictReader(stream))
with (kit / "field/responses.csv").open(newline="") as stream:
    responses = csv.DictReader(stream)
    assert responses.fieldnames is not None
    with (kit / "synthetic-responses.csv").open("x", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=responses.fieldnames)
        writer.writeheader()
        for i, (row, order) in enumerate(zip(responses, actual, strict=True)):
            row["status"] = "tasted"
            fake = {"reference": 5 + i % 2, "beere_kuerbiskern": 5 + i % 3, "honig": 6 + i % 3}
            for pos, column in enumerate(("first", "second", "third"), 1):
                row[f"served_{pos}"] = order[column]
                row[f"score_{pos}"] = fake[keys[order[column]]]
            writer.writerow(row)
