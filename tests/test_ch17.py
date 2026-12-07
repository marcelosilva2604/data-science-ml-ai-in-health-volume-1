"""Check the key numbers quoted in the Chapter 16 text against the data. Run: python tests/test_ch17.py"""
from pathlib import Path
import json
import pandas as pd
from scipy import stats

d = pd.read_csv(Path(__file__).resolve().parents[1] / "chapters/ch17/data/diabetes.csv")
e = d[d.group == "education"]; u = d[d.group == "usual"]
dh = e.hba1c_6 - e.hba1c_0
mw = stats.mannwhitneyu(e.events, u.events)
t = pd.crosstab(e.hypo_before, e.hypo_after)
checks = {
    "rows": (len(d), 120), "arms": ((len(e), len(u)), (60, 60)),
    "sign": ((int((dh < 0).sum()), int((dh > 0).sum()), int((dh == 0).sum())), (46, 11, 3)),
    "mcnemar": ((int(t.loc["yes", "no"]), int(t.loc["no", "yes"])), (12, 2)),
    "mw": ((mw.statistic, round(mw.pvalue, 3)), (1326.0, 0.012)),
    "kw": (round(stats.kruskal(*[x.events for _, x in d.groupby("clinic")]).statistic, 2), 10.45),
    "friedman": (round(stats.friedmanchisquare(d.distress_0, d.distress_3, d.distress_6).statistic, 1), 71.8),
    "spearman": (round(stats.spearmanr(d.cost, d.events).statistic, 2), 0.30),
}
bad = {k: v for k, v in checks.items() if v[0] != v[1]}
assert not bad, bad
print("all", len(checks), "checks pass")

expected = ["3.3118", "5.79", "826.5", "125.9", "1326.0", "10.45", "71.8", "0.297", "0.215", "0.031", "0.48", "0.632", "0.263", "5.0", "67.3", "8.4", "177.0", "1476.0", "0.0319", "0.0048", "0.0438", "0.556", "0.151"]
for name in ("ch17_nonparametric_en.ipynb", "ch17_nao_parametricos_pt.ipynb"):
    path = Path(__file__).resolve().parents[1] / "chapters/ch17" / name
    if not path.exists():
        continue
    text = " ".join("".join(o.get("text", "")) for c in json.load(open(path))["cells"] if c["cell_type"] == "code" for o in c.get("outputs", []))
    missing = [v for v in expected if v not in text]
    assert not missing, (name, missing)
    print(name, "carries all", len(expected), "numbers of the book")
