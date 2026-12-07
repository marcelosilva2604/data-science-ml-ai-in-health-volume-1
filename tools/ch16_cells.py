"""All code cells of the Chapter 16 notebook (Part A by book section, and Part B): one cell each, reasoning as numbered
comments, output as plain sentences. Beginner-friendly Python: print with commas, round(), no f-strings, no helper functions.
Written once in English; the Portuguese cell is the same code with every comment and printed text translated whole through
the PT table in tools/ch16_pt.py (added with the Portuguese edition)."""
import re

try:
    from ch16_pt import PT
except ImportError:
    PT = {}


def tr(code):
    def comment(m):
        text = m.group(2)
        if text not in PT:
            raise KeyError("comment not translated: " + text)
        return m.group(1) + "# " + PT[text]
    def literal(m):
        text = m.group(1)
        if text in PT:
            return '"' + PT[text] + '"'
        if " " in text or text.endswith(":") or text.endswith("="):
            raise KeyError("string not translated: " + text)
        return m.group(0)
    code = re.sub(r'(^|\s)# ([^\n"]*)', comment, code, flags=re.M)
    return re.sub(r'"([^"\n]*)"', literal, code)


LOAD = '''# 1. Read the diabetes file: one row is one patient
import numpy as np
import pandas as pd
from math import sqrt, log2
from scipy import stats

df = pd.read_csv("data/diabetes.csv")
education = df[df["group"] == "education"]
usual = df[df["group"] == "usual"]

# 2. Count rows and columns
rows, columns = df.shape
print("The diabetes file has", rows, "rows (one per patient) and", columns, "columns.")
df.head()                                      # The first five rows
'''

C_ASSUME = '''# 1. Samples of 20 from a skewed (lognormal) distribution: equal populations, then a shift of 0.8 on the log scale (4,000 pairs each)
rng = np.random.default_rng(17)
t_null = 0
mw_null = 0
t_shift = 0
mw_shift = 0
for repetition in range(4000):
    a = rng.lognormal(0, 1.0, 20)
    b = rng.lognormal(0, 1.0, 20)
    c = rng.lognormal(0.8, 1.0, 20)
    t_null = t_null + (stats.ttest_ind(a, b).pvalue < 0.05)
    mw_null = mw_null + (stats.mannwhitneyu(a, b).pvalue < 0.05)
    t_shift = t_shift + (stats.ttest_ind(a, c).pvalue < 0.05)
    mw_shift = mw_shift + (stats.mannwhitneyu(a, c).pvalue < 0.05)
print("Equal populations: t-test rejects", round(100 * t_null / 4000, 1), "%; Mann-Whitney rejects", round(100 * mw_null / 4000, 1), "%")
print("Shifted population: t-test power", round(100 * t_shift / 4000, 1), "%; Mann-Whitney power", round(100 * mw_shift / 4000, 1), "%")
'''

C_CHECK = '''# 1. Skewness and the Shapiro-Wilk test for HbA1c at enrollment, events, and cost
for name in ("hba1c_0", "events", "cost"):
    w, p = stats.shapiro(df[name])
    print(name, ": skewness", round(stats.skew(df[name]), 2), "; Shapiro-Wilk W =", round(w, 3), ", p =", p)
w, p = stats.shapiro(np.log(df["cost"]))
print("log of cost : Shapiro-Wilk W =", round(w, 3), ", p =", round(p, 2))

# 2. The change in HbA1c in the education arm
change = education["hba1c_6"] - education["hba1c_0"]
print("Change in HbA1c (education): mean", round(change.mean(), 3), "; median", round(change.median(), 2), "; skewness", round(stats.skew(change), 2), "; Shapiro-Wilk p =", round(stats.shapiro(change).pvalue, 3))
'''

C_LOG = '''# 1. Cost on the original and on the log scale
log_cost = np.log(df["cost"])
print("Cost: mean", round(df["cost"].mean(), 1), "; median", df["cost"].median(), "; skewness", round(stats.skew(df["cost"]), 2))
print("Log cost: skewness", round(stats.skew(log_cost), 2), "; Shapiro-Wilk p =", round(stats.shapiro(log_cost).pvalue, 3))

# 2. Geometric mean and its 95% interval (t-interval on the log scale)
se_log = log_cost.std(ddof=1) / sqrt(len(log_cost))
t_mult = stats.t.ppf(0.975, len(log_cost) - 1)
print("Geometric mean:", round(np.exp(log_cost.mean()), 1), "; 95% CI", round(np.exp(log_cost.mean() - t_mult * se_log), 1), "to", round(np.exp(log_cost.mean() + t_mult * se_log), 1))

# 3. Ratio of geometric means, education over usual care, with Welch's t-test on the log scale
log_e = np.log(education["cost"])
log_u = np.log(usual["cost"])
diff_log = log_e.mean() - log_u.mean()
se_diff = sqrt(log_e.var(ddof=1) / len(log_e) + log_u.var(ddof=1) / len(log_u))
welch = stats.ttest_ind(log_e, log_u, equal_var=False)
margin = stats.t.ppf(0.975, welch.df) * se_diff
print("Ratio of geometric means:", round(np.exp(diff_log), 3), "; 95% CI", round(np.exp(diff_log - margin), 3), "to", round(np.exp(diff_log + margin), 3), "; Welch p =", round(welch.pvalue, 3))
'''

C_SIGN = '''# 1. Direction of the change in HbA1c in the education arm
change = education["hba1c_6"] - education["hba1c_0"]
n_dec = int((change < 0).sum())
n_inc = int((change > 0).sum())
n_zero = int((change == 0).sum())
print("Decreases:", n_dec, "; increases:", n_inc, "; no change (dropped):", n_zero)

# 2. Sign test: binomial test of p = 1/2 among the non-zero changes
result = stats.binomtest(n_dec, n_dec + n_inc, 0.5)
print("Sign test: p =", result.pvalue, "; exact 95% CI for the share of decreases:", round(result.proportion_ci(method="exact").low, 2), "to", round(result.proportion_ci(method="exact").high, 2))

# 3. Ties counted half and half (Dixon and Mood): the three unchanged pairs split between the signs
for k in (47, 48):
    print("Ties split,", k, "decreases of 60: p =", stats.binomtest(k, 60, 0.5).pvalue)
'''

C_MCNEMAR = '''# 1. Hypoglycemia before and after enrollment in the education arm
table = pd.crosstab(education["hypo_before"], education["hypo_after"])
print(table)
print("Any event before:", int((education["hypo_before"] == "yes").sum()), "; after:", int((education["hypo_after"] == "yes").sum()))

# 2. McNemar's test from the discordant pairs
b = table.loc["yes", "no"]
c = table.loc["no", "yes"]
print("Discordant pairs: b =", b, "; c =", c, "; exact p =", round(stats.binomtest(b, b + c, 0.5).pvalue, 5))
chi2 = (abs(b - c) - 1) ** 2 / (b + c)
print("Chi-square with continuity correction:", round(chi2, 2), "; p =", round(stats.chi2.sf(chi2, 1), 5), "; paired odds ratio:", round(b / c, 1))
'''

C_WILCOXON = '''# 1. Ranks of the absolute non-zero changes and the sums of ranks
# HbA1c has one decimal: work in tenths of a point so that equal changes are exactly tied
change = (education["hba1c_6"] * 10).round().astype(int) - (education["hba1c_0"] * 10).round().astype(int)
nonzero = change[change != 0]
ranks = stats.rankdata(np.abs(nonzero))
w_plus = ranks[nonzero.values > 0].sum()
w_minus = ranks[nonzero.values < 0].sum()
n = len(nonzero)
print("n =", n, "; W+ =", w_plus, "; W- =", w_minus)

# 2. Null mean, standard deviation, and the normal approximation
mean_w = n * (n + 1) / 4
sd_w = sqrt(n * (n + 1) * (2 * n + 1) / 24)
print("Null mean:", mean_w, "; null standard deviation:", round(sd_w, 1), "; z =", round((w_plus - mean_w) / sd_w, 2))
print("scipy wilcoxon p =", stats.wilcoxon(change, method="approx", correction=False).pvalue, "; paired t-test p =", stats.ttest_1samp(change, 0).pvalue, "; t =", round(stats.ttest_1samp(change, 0).statistic, 2))

# 3. Hodges-Lehmann estimate: median of the Walsh averages
values = nonzero.values
walsh = []
for i in range(len(values)):
    for j in range(i, len(values)):
        walsh.append((values[i] + values[j]) / 20)
print("Hodges-Lehmann shift:", round(float(np.median(walsh)), 2), "points")

# 4. Exact test for the first 8 non-zero changes: list all 2^8 sign assignments of the ranks 1 to 8
import itertools
first8 = nonzero.values[:8]
ranks8 = stats.rankdata(np.abs(first8))
w8 = ranks8[first8 > 0].sum()
all_w = [sum(rank for rank, sign in zip(range(1, 9), signs) if sign) for signs in itertools.product([0, 1], repeat=8)]
exact_p = 2 * np.mean(np.array(all_w) <= min(w8, 36 - w8))
print("First 8 changes: W+ =", w8, "; exact two-sided p =", round(exact_p, 4), "; normal approximation p =", round(2 * stats.norm.cdf((min(w8, 36 - w8) - 18) / sqrt(8 * 9 * 17 / 24)), 4))
'''

C_MW = '''# 1. Events in each arm
print("Education: mean", round(education["events"].mean(), 2), "; median", education["events"].median(), "; usual: mean", round(usual["events"].mean(), 2), "; median", usual["events"].median())
print("Distinct values of events:", df["events"].nunique())

# 2. Ranks of all 120 observations and the Mann-Whitney test
rank_all = stats.rankdata(df["events"])
n1 = len(education)
n2 = len(usual)
rank_edu = rank_all[(df["group"] == "education").values]
rank_usual = rank_all[(df["group"] == "usual").values]
u_edu = rank_edu.sum() - n1 * (n1 + 1) / 2
print("Mean rank: education", round(rank_edu.mean(), 1), "; usual", round(rank_usual.mean(), 1), "; U (education) =", u_edu, "; null mean:", n1 * n2 / 2)
mw = stats.mannwhitneyu(education["events"], usual["events"], alternative="two-sided")
print("Mann-Whitney: U =", mw.statistic, "; p =", round(mw.pvalue, 4), "; Welch t-test p =", round(stats.ttest_ind(education["events"], usual["events"], equal_var=False).pvalue, 4))

# 3. Probability of superiority from U
print("P(education > usual) + half the ties:", round(u_edu / (n1 * n2), 3), "; the other way:", round(1 - u_edu / (n1 * n2), 3))

# 4. Variance of U with the tie correction
values, counts = np.unique(df["events"], return_counts=True)
tie_sum = (counts ** 3 - counts).sum()
var_u = n1 * n2 / 12 * ((n1 + n2 + 1) - tie_sum / ((n1 + n2) * (n1 + n2 - 1)))
z_u = (u_edu - n1 * n2 / 2 + 0.5) / sqrt(var_u)
print("Tie sum:", tie_sum, "; standard deviation with ties:", round(sqrt(var_u), 1), "; without ties:", round(sqrt(n1 * n2 * (n1 + n2 + 1) / 12), 1), "; z =", round(z_u, 2), "; p =", round(2 * stats.norm.sf(abs(z_u)), 4))
'''

C_MEDIANS = '''# 1. Exponential against normal with the same median (0.69), 100 each, 4,000 trials
rng = np.random.default_rng(17)
rejected = 0
for repetition in range(4000):
    a = rng.exponential(1, 100)
    b = rng.normal(np.log(2), 0.2, 100)
    rejected = rejected + (stats.mannwhitneyu(a, b).pvalue < 0.05)
print("Medians equal (0.69), shapes different: Mann-Whitney rejects in", round(100 * rejected / 4000, 1), "% of the trials")

# 2. Brunner-Munzel test for the events of the two arms
bm = stats.brunnermunzel(education["events"], usual["events"])
print("Brunner-Munzel: statistic", round(bm.statistic, 2), "; p =", round(bm.pvalue, 4))
'''

C_KW = '''# 1. Kruskal-Wallis test of events by clinic
groups = [df[df["clinic"] == c]["events"].values for c in ("A", "B", "C")]
kw = stats.kruskal(*groups)
rank_events = stats.rankdata(df["events"])
mean_ranks = [round(rank_events[(df["clinic"] == c).values].mean(), 1) for c in ("A", "B", "C")]
print("Medians:", [float(np.median(g)) for g in groups], "; mean ranks:", mean_ranks, "; H =", round(kw.statistic, 2), "; p =", round(kw.pvalue, 4), "; epsilon squared:", round(kw.statistic / (len(df) - 1), 3))

# 2. Dunn's pairwise comparisons with Bonferroni
N = len(df)
sizes = {c: int((df["clinic"] == c).sum()) for c in ("A", "B", "C")}
ranks = {c: rank_events[(df["clinic"] == c).values].mean() for c in ("A", "B", "C")}
tie_sum = sum(t ** 3 - t for t in np.unique(df["events"], return_counts=True)[1])
print("Tie sum:", tie_sum)
for a, b in (("A", "B"), ("A", "C"), ("B", "C")):
    z = (ranks[a] - ranks[b]) / sqrt((N * (N + 1) / 12 - tie_sum / (12 * (N - 1))) * (1 / sizes[a] + 1 / sizes[b]))
    print(a, "against", b, ": z =", round(z, 2), "; raw p =", round(2 * stats.norm.sf(abs(z)), 4), "; Bonferroni p =", round(min(1, 6 * stats.norm.sf(abs(z))), 4))
'''

C_FRIEDMAN = '''# 1. Friedman test of distress at the three visits
scores = df[["distress_0", "distress_3", "distress_6"]]
fr = stats.friedmanchisquare(scores["distress_0"], scores["distress_3"], scores["distress_6"])
within_ranks = np.apply_along_axis(stats.rankdata, 1, scores.values)
print("Means:", scores.mean().round(2).tolist(), "; mean ranks:", within_ranks.mean(axis=0).round(2).tolist(), "; Q =", round(fr.statistic, 1), "; p =", fr.pvalue)
print("Kendall's W:", round(fr.statistic / (len(df) * 2), 2))

# 2. Pairwise Wilcoxon tests with Bonferroni (three pairs)
for a, b in (("distress_0", "distress_3"), ("distress_0", "distress_6"), ("distress_3", "distress_6")):
    p = stats.wilcoxon(scores[a], scores[b]).pvalue
    print(a, "against", b, ": p =", p, "; Bonferroni p =", min(1, 3 * p))
'''

C_CORR = '''# 1. Spearman, Kendall, and Pearson between cost and events
sp = stats.spearmanr(df["cost"], df["events"])
kd = stats.kendalltau(df["cost"], df["events"])
pe = stats.pearsonr(df["cost"], df["events"])
print("Spearman:", round(sp.statistic, 3), "; p =", round(sp.pvalue, 4), "; Kendall:", round(kd.statistic, 3), "; p =", round(kd.pvalue, 4), "; Pearson:", round(pe.statistic, 3), "; p =", round(pe.pvalue, 4))

# 1b. Kendall's tau without the correction for ties (tau-a): concordant minus discordant pairs over all pairs; scipy reports tau-b by default
x = df["cost"].values
y = df["events"].values
signs = np.sign(x[:, None] - x[None, :]) * np.sign(y[:, None] - y[None, :])
print("Kendall tau-b (scipy):", round(kd.statistic, 3), "; tau-a:", round(signs.sum() / (len(x) * (len(x) - 1)), 3))

# 2. Approximate 95% interval for Spearman's rho (Fisher transformation with standard error sqrt(1.06 / (n - 3)))
z_r = np.arctanh(sp.statistic)
se_r = sqrt(1.06 / (len(df) - 3))
print("Spearman 95% CI:", round(np.tanh(z_r - 1.96 * se_r), 2), "to", round(np.tanh(z_r + 1.96 * se_r), 2))

# 3. Spearman as the Pearson correlation of the ranks
print("Pearson of the ranks:", round(stats.pearsonr(stats.rankdata(df["cost"]), stats.rankdata(df["events"])).statistic, 3))

# 4. A small example: the first 8 patients, with ties
small = df.head(8)
rank_cost = stats.rankdata(small["cost"])
rank_events = stats.rankdata(small["events"])
d2 = ((rank_cost - rank_events) ** 2).sum()
print("Sum of squared rank differences:", d2, "; shortcut formula:", round(1 - 6 * d2 / (8 * 63), 2), "; Spearman:", round(stats.spearmanr(small["cost"], small["events"]).statistic, 2), "; Kendall (adjusted for ties):", round(stats.kendalltau(small["cost"], small["events"]).statistic, 2))
concordant = 0
discordant = 0
tied = 0
for i in range(8):
    for j in range(i + 1, 8):
        product = np.sign(small["cost"].iloc[i] - small["cost"].iloc[j]) * np.sign(small["events"].iloc[i] - small["events"].iloc[j])
        concordant = concordant + (product > 0)
        discordant = discordant + (product < 0)
        tied = tied + (product == 0)
print("Concordant:", concordant, "; discordant:", discordant, "; tied:", tied, "; (C - D) / 28 =", round((concordant - discordant) / 28, 2))
'''

C_PERM = '''# 1. Clinic C: events by arm
clinic_c = df[df["clinic"] == "C"]
ce = clinic_c[clinic_c["group"] == "education"]["events"].values
cu = clinic_c[clinic_c["group"] == "usual"]["events"].values
print("Clinic C: n =", len(ce), "and", len(cu), "; means", round(ce.mean(), 2), "and", round(cu.mean(), 2), "; difference", round(ce.mean() - cu.mean(), 2))
print("Welch p =", round(stats.ttest_ind(ce, cu, equal_var=False).pvalue, 3), "; Mann-Whitney p =", round(stats.mannwhitneyu(ce, cu).pvalue, 3))

# 2. Exact permutation test: count the assignments of 15 of the 30 patients to education by dynamic programming over the sums
from math import comb
pooled = np.concatenate([ce, cu])
observed = ce.mean() - cu.mean()
counts = [dict() for k in range(len(ce) + 1)]
counts[0][0] = 1
for value in pooled:
    for k in range(len(ce), 0, -1):
        for total, ways in list(counts[k - 1].items()):
            counts[k][total + int(value)] = counts[k].get(total + int(value), 0) + ways
center = pooled.sum() * len(ce) / len(pooled)
extreme = sum(ways for total, ways in counts[len(ce)].items() if abs(total - center) >= abs(ce.sum() - center) - 1e-9)
print("Assignments:", comb(len(pooled), len(ce)), "; at least as extreme:", extreme, "; exact permutation p =", round(extreme / comb(len(pooled), len(ce)), 4))

# 2b. Monte Carlo version: shuffle the labels 20,000 times
rng = np.random.default_rng(17)
pooled = np.concatenate([ce, cu])
observed = ce.mean() - cu.mean()
count = 0
for repetition in range(20000):
    shuffled = rng.permutation(pooled)
    if abs(shuffled[:len(ce)].mean() - shuffled[len(ce):].mean()) >= abs(observed) - 1e-12:
        count = count + 1
print("Permutation p =", round((count + 1) / 20001, 3))

# 3. The whole sample: the trial was randomized within clinic, so permute the labels within each clinic
events_all = df["events"].values
is_edu = (df["group"] == "education").values
clinic_rows = [np.where((df["clinic"] == c).values)[0] for c in ("A", "B", "C")]
obs_all = education["events"].mean() - usual["events"].mean()
count = 0
for repetition in range(20000):
    labels = is_edu.copy()
    for rows_c in clinic_rows:
        labels[rows_c] = rng.permutation(is_edu[rows_c])
    if abs(events_all[labels].mean() - events_all[~labels].mean()) >= abs(obs_all) - 1e-12:
        count = count + 1
print("Whole sample, within clinics: permutation p =", round((count + 1) / 20001, 4), "; Welch p =", round(stats.ttest_ind(education["events"], usual["events"], equal_var=False).pvalue, 4))
'''

C_BOOT = '''# 1. Bootstrap the difference in mean and median events (usual minus education), 5,000 samples
rng = np.random.default_rng(17)
e_ev = education["events"].values
u_ev = usual["events"].values
boot_mean = []
boot_median = []
for repetition in range(5000):
    u_s = rng.choice(u_ev, len(u_ev))
    e_s = rng.choice(e_ev, len(e_ev))
    boot_mean.append(u_s.mean() - e_s.mean())
    boot_median.append(np.median(u_s) - np.median(e_s))
print("Mean difference:", round(u_ev.mean() - e_ev.mean(), 2), "; percentile 95% CI:", np.round(np.percentile(boot_mean, [2.5, 97.5]), 2).tolist())
print("t-based 95% CI:", round(stats.ttest_ind(u_ev, e_ev, equal_var=False).confidence_interval().low, 2), "to", round(stats.ttest_ind(u_ev, e_ev, equal_var=False).confidence_interval().high, 2))
print("Median difference:", np.median(u_ev) - np.median(e_ev), "; percentile 95% CI:", np.round(np.percentile(boot_median, [2.5, 97.5]), 2).tolist())
'''

C_EFFECT = '''# 1. Probability of superiority, rank-biserial correlation (Cliff's delta), and the Hodges-Lehmann shift
greater = np.sum(u_ev[:, None] > e_ev[None, :])
ties = np.sum(u_ev[:, None] == e_ev[None, :])
less = np.sum(u_ev[:, None] < e_ev[None, :])
pairs = len(u_ev) * len(e_ev)
print("P(usual > education):", round(greater / pairs, 3), "; ties:", round(ties / pairs, 3), "; probability of superiority A:", round((greater + 0.5 * ties) / pairs, 3), "; Cliff's delta:", round((greater - less) / pairs, 3))
print("Hodges-Lehmann shift (usual minus education):", np.median((u_ev[:, None] - e_ev[None, :]).ravel()), "events")

# 2. Bootstrap interval for the probability of superiority
boot_a = []
for repetition in range(5000):
    u_s = rng.choice(u_ev, len(u_ev))
    e_s = rng.choice(e_ev, len(e_ev))
    boot_a.append((np.sum(u_s[:, None] > e_s[None, :]) + 0.5 * np.sum(u_s[:, None] == e_s[None, :])) / pairs)
print("Probability of superiority: 95% CI", np.round(np.percentile(boot_a, [2.5, 97.5]), 2).tolist())
'''

EX1 = '''# 1. Skewness and Shapiro-Wilk for three variables
for name in ("hba1c_0", "events", "cost"):
    print(name, ": skewness", round(stats.skew(df[name]), 2), "; Shapiro-Wilk p =", stats.shapiro(df[name]).pvalue)
'''
EX2 = '''# 1. Cost by arm on the log scale and on the original scale
print("Geometric means: education", round(np.exp(log_e.mean()), 1), "; usual", round(np.exp(log_u.mean()), 1), "; ratio", round(np.exp(diff_log), 3), "; 95% CI", round(np.exp(diff_log - margin), 3), "to", round(np.exp(diff_log + margin), 3))
print("Arithmetic means: education", round(education["cost"].mean(), 1), "; usual", round(usual["cost"].mean(), 1), "; Welch p =", round(stats.ttest_ind(education["cost"], usual["cost"], equal_var=False).pvalue, 4))
'''
EX3 = '''# 1. Sign test in each arm
for name, arm in (("Usual", usual), ("Education", education)):
    ch = arm["hba1c_6"] - arm["hba1c_0"]
    dec = int((ch < 0).sum())
    inc = int((ch > 0).sum())
    print(name, ": decreases", dec, "; increases", inc, "; ties dropped", int((ch == 0).sum()), "; sign test p =", stats.binomtest(dec, dec + inc, 0.5).pvalue)
'''
EX4 = '''# 1. McNemar's test in the usual-care arm
table_u = pd.crosstab(usual["hypo_before"], usual["hypo_after"])
print(table_u)
b_u = table_u.loc["yes", "no"]
c_u = table_u.loc["no", "yes"]
print("Before:", int((usual["hypo_before"] == "yes").sum()), "; after:", int((usual["hypo_after"] == "yes").sum()), "; b =", b_u, "; c =", c_u, "; exact p =", round(stats.binomtest(b_u, b_u + c_u, 0.5).pvalue, 4), "; paired odds ratio:", round(b_u / c_u, 1))
'''
EX5 = '''# 1. Wilcoxon signed-rank test in the usual-care arm
ch_u = (usual["hba1c_6"] * 10).round().astype(int) - (usual["hba1c_0"] * 10).round().astype(int)
nz = ch_u[ch_u != 0]
rk = stats.rankdata(np.abs(nz))
print("n =", len(nz), "; W+ =", rk[nz.values > 0].sum(), "; W- =", rk[nz.values < 0].sum(), "; p =", round(stats.wilcoxon(ch_u, method="approx", correction=False).pvalue, 4))
walsh_u = [(nz.values[i] + nz.values[j]) / 20 for i in range(len(nz)) for j in range(i, len(nz))]
print("Hodges-Lehmann shift:", round(float(np.median(walsh_u)), 2), "; mean change:", round(ch_u.mean() / 10, 2))
'''
EX6 = '''# 1. Mann-Whitney test of cost, probability of superiority, and Cliff's delta
mw_c = stats.mannwhitneyu(education["cost"], usual["cost"])
n_e = len(education)
n_u = len(usual)
a_cost = mw_c.statistic / (n_e * n_u)
print("U (education) =", mw_c.statistic, "; p =", round(mw_c.pvalue, 4), "; P(education > usual) =", round(a_cost, 3), "; P(usual > education) =", round(1 - a_cost, 3), "; Cliff's delta (usual minus education):", round(1 - 2 * a_cost, 3))
'''
EX7 = '''# 1. Brunner-Munzel and Mann-Whitney for events
print("Brunner-Munzel p =", round(stats.brunnermunzel(education["events"], usual["events"]).pvalue, 4), "; Mann-Whitney p =", round(stats.mannwhitneyu(education["events"], usual["events"]).pvalue, 4))
'''
EX8 = '''# 1. Kruskal-Wallis and Dunn-Bonferroni for cost by clinic
cost_groups = [df[df["clinic"] == c]["cost"].values for c in ("A", "B", "C")]
kw_c = stats.kruskal(*cost_groups)
rank_cost = stats.rankdata(df["cost"])
ranks_c = {c: rank_cost[(df["clinic"] == c).values].mean() for c in ("A", "B", "C")}
print("H =", round(kw_c.statistic, 2), "; p =", round(kw_c.pvalue, 4), "; epsilon squared:", round(kw_c.statistic / (len(df) - 1), 3), "; mean ranks:", {k: round(v, 1) for k, v in ranks_c.items()})
for a, b in (("A", "B"), ("A", "C"), ("B", "C")):
    z = (ranks_c[a] - ranks_c[b]) / sqrt(N * (N + 1) / 12 * (1 / sizes[a] + 1 / sizes[b]))
    print(a, "against", b, ": raw p =", round(2 * stats.norm.sf(abs(z)), 4), "; Bonferroni p =", round(min(1, 6 * stats.norm.sf(abs(z))), 4))
'''
EX9 = '''# 1. Friedman test in the education arm
scores_e = education[["distress_0", "distress_3", "distress_6"]]
fr_e = stats.friedmanchisquare(scores_e["distress_0"], scores_e["distress_3"], scores_e["distress_6"])
print("Means:", scores_e.mean().round(2).tolist(), "; Q =", round(fr_e.statistic, 1), "; p =", fr_e.pvalue, "; Kendall's W =", round(fr_e.statistic / (len(scores_e) * 2), 2))
for a, b in (("distress_0", "distress_3"), ("distress_0", "distress_6"), ("distress_3", "distress_6")):
    p = stats.wilcoxon(scores_e[a], scores_e[b]).pvalue
    print(a, "against", b, ": p =", p, "; Bonferroni p =", min(1, 3 * p))
'''
EX10 = '''# 1. HbA1c and distress at enrollment
sp2 = stats.spearmanr(df["hba1c_0"], df["distress_0"])
kd2 = stats.kendalltau(df["hba1c_0"], df["distress_0"])
pe2 = stats.pearsonr(df["hba1c_0"], df["distress_0"])
print("Spearman:", round(sp2.statistic, 3), "; p =", round(sp2.pvalue, 3), "; Kendall:", round(kd2.statistic, 3), "; p =", round(kd2.pvalue, 3), "; Pearson:", round(pe2.statistic, 3), "; p =", round(pe2.pvalue, 3))
'''
EX11 = '''# 1. Clinic B: permutation test of the difference in mean events, 20,000 shuffles
clinic_b = df[df["clinic"] == "B"]
be = clinic_b[clinic_b["group"] == "education"]["events"].values
bu = clinic_b[clinic_b["group"] == "usual"]["events"].values
rng = np.random.default_rng(17)
pooled_b = np.concatenate([be, bu])
obs_b = be.mean() - bu.mean()
count = 0
for repetition in range(20000):
    shuffled = rng.permutation(pooled_b)
    if abs(shuffled[:len(be)].mean() - shuffled[len(be):].mean()) >= abs(obs_b) - 1e-12:
        count = count + 1
print("Clinic B: n =", len(be), "and", len(bu), "; means", round(be.mean(), 2), "and", round(bu.mean(), 2), "; permutation p =", round((count + 1) / 20001, 3), "; Welch p =", round(stats.ttest_ind(be, bu, equal_var=False).pvalue, 3), "; Mann-Whitney p =", round(stats.mannwhitneyu(be, bu).pvalue, 3))
'''
EX12 = '''# 1. Bootstrap interval for the ratio of geometric means of cost (education over usual), 5,000 samples
rng = np.random.default_rng(17)
cost_e = education["cost"].values
cost_u = usual["cost"].values
ratios = []
for repetition in range(5000):
    ratios.append(np.exp(np.log(rng.choice(cost_e, len(cost_e))).mean() - np.log(rng.choice(cost_u, len(cost_u))).mean()))
print("Ratio:", round(np.exp(diff_log), 3), "; bootstrap 95% CI:", np.round(np.percentile(ratios, [2.5, 97.5]), 3).tolist(), "; t-based 95% CI:", round(np.exp(diff_log - margin), 3), "to", round(np.exp(diff_log + margin), 3))
'''


def cells(lang):
    en = lang == "en"
    T = lambda a, b: a if en else b
    code = lambda c: c if en else tr(c)
    S = []

    def sec(num, title_en, title_pt, q_en=None, q_pt=None):
        S.append(("md", "### " + num + " " + T(title_en, title_pt) + (("\\n\\n*" + T(q_en, q_pt) + "*") if q_en else "")))

    def cell(c):
        S.append(("code", code(c)))

    sec("16.1", "Introduction: the data", "Introdução: os dados")
    cell(LOAD)
    plan = [
     ("16.2", "What the assumptions do and how they fail", "O que os pressupostos fazem e como falham", C_ASSUME, "What do the assumptions of the t-test do, and how do they fail here?", "O que os pressupostos do teste t fazem, e como falham aqui?"),
     ("16.3", "Checking assumptions: describing, not deciding", "Verificar pressupostos: descrever, não decidir", C_CHECK, "How should the committee look at the assumptions of the data it has?", "Como o comitê deve olhar os pressupostos dos dados que tem?"),
     ("16.4", "Transforming the scale", "Transformar a escala", C_LOG, "Can the skewed cost be analyzed on a different scale?", "O custo assimétrico pode ser analisado em outra escala?"),
     ("16.5", "The binomial test and the sign test", "O teste binomial e o teste do sinal", C_SIGN, "Did HbA1c fall in the education arm?", "A HbA1c caiu no braço educação?"),
     ("16.6", "McNemar's test for paired proportions", "O teste de McNemar para proporções pareadas", C_MCNEMAR, "Did hypoglycemia fall in the education arm?", "A hipoglicemia caiu no braço educação?"),
     ("16.7", "The Wilcoxon signed-rank test", "O teste de postos sinalizados de Wilcoxon", C_WILCOXON, "Did HbA1c fall, using the size of the changes?", "A HbA1c caiu, usando o tamanho das variações?"),
     ("16.8", "The Mann-Whitney U test", "O teste U de Mann-Whitney", C_MW, "Do the two arms differ in hypoglycemic events?", "Os dois braços diferem nos eventos hipoglicêmicos?"),
     ("16.9", "What the Mann-Whitney test tests: the medians myth and the choice of test", "O que o teste de Mann-Whitney testa: o mito das medianas e a escolha do teste", C_MEDIANS, "Is the Mann-Whitney test a test of medians?", "O teste de Mann-Whitney é um teste de medianas?"),
     ("16.10", "The Kruskal-Wallis test", "O teste de Kruskal-Wallis", C_KW, "Do the clinics differ in events?", "Os centros diferem nos eventos?"),
     ("16.11", "The Friedman test", "O teste de Friedman", C_FRIEDMAN, "Did distress fall over the three visits?", "O sofrimento caiu nas três consultas?"),
     ("16.12", "Testing a rank correlation: Spearman and Kendall", "Testar uma correlação de postos: Spearman e Kendall", C_CORR, "Are cost and events associated?", "Custo e eventos estão associados?"),
     ("16.13", "Permutation tests", "Testes de permutação", C_PERM, "Can an exact answer be given in a small clinic?", "Pode-se dar uma resposta exata em um centro pequeno?"),
     ("16.14", "The bootstrap confidence interval", "O intervalo de confiança por bootstrap", C_BOOT, "What is a confidence interval for the difference in events?", "Qual é um intervalo de confiança para a diferença nos eventos?"),
     ("16.15", "Effect sizes for rank comparisons", "Tamanhos de efeito para comparações de postos", C_EFFECT, "How large is the difference between the arms?", "Qual é o tamanho da diferença entre os braços?"),
    ]
    for num, te, tp, c, qe, qp in plan:
        sec(num, te, tp, qe, qp)
        cell(c)
    exs = [("Skewness and normality", "Assimetria e normalidade", EX1), ("Cost on the log scale", "Custo na escala logarítmica", EX2),
           ("Sign test in each arm", "Teste do sinal em cada braço", EX3), ("McNemar in the usual-care arm", "McNemar no braço cuidado usual", EX4),
           ("Signed-rank in the usual-care arm", "Postos sinalizados no braço cuidado usual", EX5), ("Mann-Whitney for cost", "Mann-Whitney para custo", EX6),
           ("Brunner-Munzel", "Brunner-Munzel", EX7), ("Kruskal-Wallis for cost by clinic", "Kruskal-Wallis para custo por centro", EX8),
           ("Friedman in the education arm", "Friedman no braço educação", EX9), ("Rank correlations", "Correlações de postos", EX10),
           ("Permutation test in clinic B", "Teste de permutação no centro B", EX11), ("Bootstrap for the cost ratio", "Bootstrap para a razão dos custos", EX12)]
    return S, [(i + 1, T(a, b), code(c)) for i, (a, b, c) in enumerate(exs)]
