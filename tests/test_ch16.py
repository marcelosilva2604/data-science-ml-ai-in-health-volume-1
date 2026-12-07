"""Check the key numbers quoted in the Chapter 15 text against the data. Run: python tests/test_ch16.py"""
from pathlib import Path
import json
import pandas as pd
from math import sqrt
from scipy import stats

d = pd.read_csv(Path(__file__).resolve().parents[1] / "chapters/ch16/data/knee.csv")
g = {p: d[d.program == p].pain_w12.values for p in ("land", "water", "home")}
f = stats.f_oneway(*g.values())
checks = {
    "rows": (len(d), 180), "sizes": (tuple(len(v) for v in g.values()), (70, 62, 48)),
    "means": (tuple(round(v.mean(), 1) for v in g.values()), (49.6, 42.1, 54.4)),
    "F": (round(f.statistic, 2), 10.46), "p": (f.pvalue < 0.001, True),
    "eta2": (round(sum(len(v) * (v.mean() - d.pain_w12.mean()) ** 2 for v in g.values()) / ((d.pain_w12 - d.pain_w12.mean()) ** 2).sum(), 3), 0.106),
}
bad = {k: v for k, v in checks.items() if v[0] != v[1]}
assert not bad, bad
print("all", len(checks), "checks pass")

expected = ["10.4571", "0.656", "9.019", "-8.59", "3.343", "0.00663", "0.344", "4.528", "105.38", "0.878", "13.32", "0.855", "158", "11.6", "20.1", "29.2", "128.06", "432", "-18.41", "-6.2", "2.2195", "-13.1", "-19.49", "0.917", "5.5", "487.0", "159", "969"]
for name in ("ch16_anova_en.ipynb", "ch16_anova_pt.ipynb"):
    path = Path(__file__).resolve().parents[1] / "chapters/ch16" / name
    if not path.exists():
        continue
    text = " ".join("".join(o.get("text", "")) for c in json.load(open(path))["cells"] if c["cell_type"] == "code" for o in c.get("outputs", []))
    missing = [v for v in expected if v not in text]
    assert not missing, (name, missing)
    print(name, "carries all", len(expected), "numbers of the book")
