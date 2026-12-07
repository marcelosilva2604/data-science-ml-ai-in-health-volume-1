"""Generate the Chapter 17 record: 120 adults with type 2 diabetes in three clinics, randomized to a diabetes education program or usual care.

One row is one patient. Columns: patient_id, clinic (A, B, C), group (education or usual), hba1c_0 and hba1c_6 (HbA1c in %, at enrollment and after 6
months), events (hypoglycemic events in the 6 months after enrollment, a count), cost (diabetes care cost in the 6 months, US dollars), hypo_before and
hypo_after (any hypoglycemic event in the 6 months before and the 6 months after enrollment, yes/no; hypo_after is events > 0), distress_0, distress_3, distress_6 (diabetes
distress scale from 0 to 10 at enrollment, 3 and 6 months). Teaching values, not estimates for a real program. Seed 17. Running time: about one second.
"""
from pathlib import Path
import csv
import math
import random

CLINICS = {"A": 50, "B": 40, "C": 30}


def generate(output_dir=None):
    output_dir = Path(output_dir) if output_dir is not None else Path(__file__).resolve().parent / "data"
    output_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(17)
    side = random.Random(1717)  # separate stream for the pre-enrollment events
    rows = []
    for clinic, n in CLINICS.items():
        groups = ["education"] * (n // 2) + ["usual"] * (n - n // 2)
        rng.shuffle(groups)
        for g in groups:
            edu = g == "education"
            h0 = max(6.5, rng.gauss(8.7, 1.2))
            h6 = h0 - (0.75 if edu else 0.25) + rng.gauss(0, 0.9)
            mean_events = (1.6 if edu else 2.6) * (1.35 if clinic == "C" else 1.0) * (0.8 if clinic == "A" else 1.0)
            r = 1.2
            lam = rng.gammavariate(r, mean_events / r)
            events = 0
            L = math.exp(-lam); p = 1.0
            while True:
                p *= rng.random()
                if p <= L:
                    break
                events += 1
            cost = math.exp(rng.gauss(6.9 + 0.22 * math.log(1 + events) + (0.15 if clinic == "C" else 0), 0.55))
            rng.random(); rng.random()  # two draws kept so that every other column of the file stays as in the first version
            # Any hypoglycemic event in the 6 months before and after enrollment, coherent with the event count: the same patient frailty
            # (lam) acts in both periods, and before enrollment both arms have the same mean (2.6, times the clinic factor).
            lam_before = lam * 2.6 / (1.6 if edu else 2.6)
            Lb = math.exp(-lam_before); pb = 1.0; before_events = 0
            while True:
                pb *= side.random()
                if pb <= Lb:
                    break
                before_events += 1
            before = before_events > 0
            after = events > 0
            d0 = min(10, max(0, round(rng.gauss(5.8, 1.9))))
            drop3 = (1.0 if edu else 0.4); drop6 = (1.8 if edu else 0.7)
            d3 = min(10, max(0, round(d0 - drop3 + rng.gauss(0, 1.3))))
            d6 = min(10, max(0, round(d0 - drop6 + rng.gauss(0, 1.5))))
            rows.append({"clinic": clinic, "group": g, "hba1c_0": round(h0, 1), "hba1c_6": round(h6, 1), "events": events, "cost": round(cost),
                         "hypo_before": "yes" if before else "no", "hypo_after": "yes" if after else "no", "distress_0": d0, "distress_3": d3, "distress_6": d6})
    rng.shuffle(rows)
    for i, r in enumerate(rows, 1):
        r["patient_id"] = f"P{i:03d}"
    cols = ["patient_id", "clinic", "group", "hba1c_0", "hba1c_6", "events", "cost", "hypo_before", "hypo_after", "distress_0", "distress_3", "distress_6"]
    with open(output_dir / "diabetes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows([{c: r[c] for c in cols} for r in rows])
    print(len(rows), "patients written")


if __name__ == "__main__":
    generate()
