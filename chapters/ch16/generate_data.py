"""Generate the Chapter 16 record: 180 adults with knee osteoarthritis in a physiotherapy service, randomized to three exercise programs.

One row is one patient. Columns: patient_id, program (land, water, home), age_group (under65, 65plus), and the pain score (WOMAC pain, 0 to 100,
higher is worse) at week 0, 4, 8, and 12: pain_w0, pain_w4, pain_w8, pain_w12. Group sizes are 70 (land), 62 (water), 48 (home). The home program has
the largest spread. Teaching values, not estimates for a real service. Seed 16. Running time: about one second.
"""
from pathlib import Path
import csv
import random

SIZES = {"land": 70, "water": 62, "home": 48}
SD_NOISE = {"land": 8.0, "water": 7.5, "home": 11.5}
REDUCTION = {"land": 15.0, "water": 17.0, "home": 8.0}
AGE_SHIFT = {"land": -4.0, "water": 6.0, "home": 0.0}   # extra reduction at week 12 in the 65 plus group
FRACTION = {0: 0.0, 4: 0.40, 8: 0.75, 12: 1.0}


def generate(output_dir=None):
    output_dir = Path(output_dir) if output_dir is not None else Path(__file__).resolve().parent / "data"
    output_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(16)
    rows = []
    pid = 0
    for program, n in SIZES.items():
        for _ in range(n):
            pid += 1
            age = "65plus" if rng.random() < 0.45 else "under65"
            base = rng.gauss(62, 9)
            subject = rng.gauss(0, 5)
            red = REDUCTION[program] + (AGE_SHIFT[program] if age == "65plus" else 0.0)
            row = {"patient_id": f"P{pid:03d}", "program": program, "age_group": age}
            for w, f in FRACTION.items():
                noise = 0.0 if w == 0 else rng.gauss(0, SD_NOISE[program] * (0.6 + 0.4 * f))
                v = base - red * f + subject * (0 if w == 0 else 1) + noise
                row[f"pain_w{w}"] = int(min(100, max(0, round(v))))
            rows.append(row)
    rng.shuffle(rows)
    for i, r in enumerate(rows, 1):
        r["patient_id"] = f"P{i:03d}"
    with open(output_dir / "knee.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "patients written")


if __name__ == "__main__":
    generate()
