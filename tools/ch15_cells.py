"""All code cells of the Chapter 15 notebook (Part A by book section, and Part B): one cell each, reasoning as numbered
comments, output as plain sentences. Beginner-friendly Python: print with commas, round(), no f-strings, no helper functions.
Written once in English; the Portuguese cell is the same code with every comment and printed text translated whole through
the PT table in tools/ch15_pt.py (added with the Portuguese edition)."""
import re

try:
    from ch15_pt import PT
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


LOAD = '''# 1. Read the knee file: one row is one patient
import numpy as np
import pandas as pd
from math import sqrt, ceil
from scipy import stats, integrate, optimize
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.stats.multicomp import pairwise_tukeyhsd
from statsmodels.stats.oneway import anova_oneway
from statsmodels.stats.power import FTestAnovaPower

df = pd.read_csv("data/knee.csv")

# 2. Count rows and columns
rows, columns = df.shape
print("The knee file has", rows, "rows (one per patient) and", columns, "columns.")
df.head()                                      # The first five rows
'''

C_MULTI = '''# 1. Pain at week 12 in each program: sizes, means, and standard deviations
programs = ["land", "water", "home"]
groups = {}
for program in programs:
    groups[program] = df[df["program"] == program]["pain_w12"].values
    print(program, ": n =", len(groups[program]), "; mean", round(groups[program].mean(), 2), "; standard deviation", round(groups[program].std(ddof=1), 2))

# 2. 4,000 simulated trials with equal means: three t-tests against one F test
pooled_sd = sqrt(sum((len(groups[p]) - 1) * groups[p].var(ddof=1) for p in programs) / (len(df) - 3))
rng = np.random.default_rng(16)
any_t = 0
any_f = 0
for repetition in range(4000):
    s = [rng.normal(0, pooled_sd, n) for n in (70, 62, 48)]
    p_pairs = [stats.ttest_ind(s[0], s[1]).pvalue, stats.ttest_ind(s[0], s[2]).pvalue, stats.ttest_ind(s[1], s[2]).pvalue]
    any_t = any_t + (min(p_pairs) < 0.05)
    any_f = any_f + (stats.f_oneway(s[0], s[1], s[2]).pvalue < 0.05)
print("Pooled standard deviation:", round(pooled_sd, 2), "; some pair significant:", round(100 * any_t / 4000, 1), "%; F test significant:", round(100 * any_f / 4000, 1), "%")
print("Independent tests: 3 pairs", round(1 - 0.95 ** 3, 3), "; 10 groups (45 pairs)", round(1 - 0.95 ** 45, 3))
'''

C_PART = '''# 1. Six patients of each program: values, group means, and the grand mean
small = {}
for program in programs:
    small[program] = df[df["program"] == program]["pain_w12"].values[:6]
    print(program, small[program].tolist(), "; mean", round(small[program].mean(), 2), "; variance", round(small[program].var(ddof=1), 1))
everyone = np.concatenate([small[p] for p in programs])
grand = everyone.mean()

# 2. Sums of squares: between, within, and total
ss_b = sum(6 * (small[p].mean() - grand) ** 2 for p in programs)
ss_w = sum(((small[p] - small[p].mean()) ** 2).sum() for p in programs)
ss_t = ((everyone - grand) ** 2).sum()
print("Grand mean:", round(grand, 2), "; SS between:", round(ss_b, 2), "; SS within:", round(ss_w, 2), "; SS total:", round(ss_t, 2), "; sum of the two:", round(ss_b + ss_w, 2))
print("Share between:", round(ss_b / ss_t, 3))
'''

C_F = '''# 1. Mean squares, F, critical value, and p-value for the 18 patients
ms_b = ss_b / 2
ms_w = ss_w / 15
f_small = ms_b / ms_w
print("MS between:", round(ms_b, 2), "; MS within:", round(ms_w, 2), "; F =", round(f_small, 3), "; critical value:", round(stats.f.ppf(0.95, 2, 15), 3), "; p =", round(stats.f.sf(f_small, 2, 15), 4))

# 2. The same test with scipy
print("scipy f_oneway:", round(stats.f_oneway(small["land"], small["water"], small["home"]).statistic, 3), round(stats.f_oneway(small["land"], small["water"], small["home"]).pvalue, 4))

# 3. With two groups, F is the square of Student's t
two = stats.ttest_ind(small["land"], small["water"])
print("Two groups: t squared =", round(two.statistic ** 2, 4), "; F =", round(stats.f_oneway(small["land"], small["water"]).statistic, 4), "; same p:", round(two.pvalue, 4), round(stats.f_oneway(small["land"], small["water"]).pvalue, 4))
'''

C_TABLE = '''# 1. The analysis of variance table for the 180 patients
model = smf.ols("pain_w12 ~ C(program)", df).fit()
table = sm.stats.anova_lm(model, typ=2)
print(table.round(4))

# 2. The same analysis as a regression with home as the reference
reg = smf.ols("pain_w12 ~ C(program, Treatment('home'))", df).fit()
print("Coefficients:", reg.params.round(2).tolist(), "; regression F =", round(reg.fvalue, 2), "; R squared =", round(reg.rsquared, 3))

# 3. Pooled standard deviation, critical value, and the share of variation between programs
ss_between = table["sum_sq"]["C(program)"]
ss_within = table["sum_sq"]["Residual"]
ms_within = ss_within / 177
print("MS within:", round(ms_within, 2), "; pooled standard deviation:", round(sqrt(ms_within), 2), "; critical F(2, 177):", round(stats.f.ppf(0.95, 2, 177), 3), "; share between:", round(ss_between / (ss_between + ss_within), 3))
'''

C_ASSUME = '''# 1. Residual skewness, the ratio of variances, and Levene's test (around the median)
print("Residual skewness:", round(stats.skew(model.resid), 2), "; variance ratio:", round((max(g.std(ddof=1) for g in groups.values()) / min(g.std(ddof=1) for g in groups.values())) ** 2, 2))
print("Levene (median): p =", round(stats.levene(groups["land"], groups["water"], groups["home"], center="median").pvalue, 3))

# 2. Welch's F
welch = anova_oneway([groups["land"], groups["water"], groups["home"]], use_var="unequal", welch_correction=True)
print("Welch F =", round(welch.statistic, 3), "; degrees of freedom", welch.df_num, round(welch.df_denom, 1), "; p =", round(welch.pvalue, 5))

# 3. Type I error with equal means, the observed spreads and sizes (2,000 trials)
rng = np.random.default_rng(16)
sds = [groups[p].std(ddof=1) for p in programs]
sizes = [len(groups[p]) for p in programs]
classical = 0
welch_rej = 0
for repetition in range(2000):
    s = [rng.normal(0, sds[i], sizes[i]) for i in range(3)]
    classical = classical + (stats.f_oneway(s[0], s[1], s[2]).pvalue < 0.05)
    welch_rej = welch_rej + (anova_oneway(s, use_var="unequal", welch_correction=True).pvalue < 0.05)
print("Observed pattern: classical", round(100 * classical / 2000, 1), "%; Welch", round(100 * welch_rej / 2000, 1), "%")

# 4. A stylized pattern: standard deviations 3, 2, 1 in groups of 10, 20, 40
classical = 0
welch_rej = 0
for repetition in range(2000):
    s = [rng.normal(0, sd, n) for sd, n in ((3, 10), (2, 20), (1, 40))]
    classical = classical + (stats.f_oneway(s[0], s[1], s[2]).pvalue < 0.05)
    welch_rej = welch_rej + (anova_oneway(s, use_var="unequal", welch_correction=True).pvalue < 0.05)
print("Stylized pattern: classical", round(100 * classical / 2000, 1), "%; Welch", round(100 * welch_rej / 2000, 1), "%")
'''

C_POSTHOC = '''# 1. A planned contrast: the average of land and water against home
contrast = (groups["land"].mean() + groups["water"].mean()) / 2 - groups["home"].mean()
se_contrast = sqrt(ms_within * (0.25 / 70 + 0.25 / 62 + 1 / 48))
t_contrast = contrast / se_contrast
margin = stats.t.ppf(0.975, 177) * se_contrast
print("Contrast:", round(contrast, 2), "; standard error:", round(se_contrast, 2), "; t =", round(t_contrast, 2), "; p =", round(2 * stats.t.sf(abs(t_contrast), 177), 5), "; 95% CI", round(contrast - margin, 2), "to", round(contrast + margin, 2))

# 2. Tukey's honestly significant difference
tukey = pairwise_tukeyhsd(df["pain_w12"], df["program"])
print(tukey.summary())
print("Studentized range, 3 groups, 177 df:", round(stats.studentized_range.ppf(0.95, 3, 177), 3))

# 3. Bonferroni and Holm p-values for the three pairs, using the within mean square
pairs = (("water", "land"), ("water", "home"), ("land", "home"))
raw = []
for a, b in pairs:
    diff = groups[a].mean() - groups[b].mean()
    se_pair = sqrt(ms_within * (1 / len(groups[a]) + 1 / len(groups[b])))
    raw.append(2 * stats.t.sf(abs(diff / se_pair), 177))
order = np.argsort(raw)
holm = [0, 0, 0]
running = 0
for rank, i in enumerate(order):
    running = max(running, min(1, (3 - rank) * raw[i]))
    holm[i] = running
for i, (a, b) in enumerate(pairs):
    print(a, "minus", b, ": raw p =", round(raw[i], 5), "; Bonferroni", round(min(1, 3 * raw[i]), 5), "; Holm", round(holm[i], 5))

# 4. Scheffe's method for the same contrast: threshold (k - 1) F and the simultaneous interval
threshold = 2 * stats.f.ppf(0.95, 2, 177)
print("Scheffe: t squared =", round(t_contrast ** 2, 2), "; threshold:", round(threshold, 2), "; simultaneous 95% CI", round(contrast - sqrt(threshold) * se_contrast, 2), "to", round(contrast + sqrt(threshold) * se_contrast, 2))

# 5. Dunnett's test against the home program: p-values from scipy, interval from the exact critical value
dunnett = stats.dunnett(groups["land"], groups["water"], control=groups["home"])
print("Dunnett p-values (land, water):", np.round(dunnett.pvalue, 5))
lam = [sqrt(70 / (70 + 48)), sqrt(62 / (62 + 48))]
nodes, wts = np.polynomial.hermite_e.hermegauss(80)
def coverage(c):
    def inner(s):
        prob = np.ones_like(nodes)
        for l in lam:
            r = sqrt(1 - l * l)
            prob = prob * (stats.norm.cdf((c * s - l * nodes) / r) - stats.norm.cdf((-c * s - l * nodes) / r))
        return (wts * prob).sum() / sqrt(2 * np.pi) * stats.chi.pdf(s * sqrt(177), 177) * sqrt(177)
    return integrate.quad(inner, 0.5, 1.6, epsabs=1e-10)[0]
c_dunnett = optimize.brentq(lambda c: coverage(c) - 0.95, 1.5, 3.5, xtol=1e-8)
diff_wh = groups["water"].mean() - groups["home"].mean()
se_wh = sqrt(ms_within * (1 / 62 + 1 / 48))
print("Dunnett critical value:", round(c_dunnett, 4), "; water minus home: 95% CI", round(diff_wh - c_dunnett * se_wh, 2), "to", round(diff_wh + c_dunnett * se_wh, 2))

# 6. Games-Howell intervals (no pooled variance): water - land, water - home, land - home
gh = stats.tukey_hsd(groups["water"], groups["land"], groups["home"], equal_var=False)
print("Games-Howell lower limits:", np.round(gh.confidence_interval().low[np.triu_indices(3, 1)], 2), "; upper limits:", np.round(gh.confidence_interval().high[np.triu_indices(3, 1)], 2))
'''

C_EFFECT = '''# 1. Eta squared, omega squared, and Cohen's f
ss_total = ss_between + ss_within
eta2 = ss_between / ss_total
omega2 = (ss_between - 2 * ms_within) / (ss_total + ms_within)
print("Eta squared:", round(eta2, 3), "; omega squared:", round(omega2, 3), "; Cohen's f:", round(sqrt(ss_between / ss_within), 3))
'''

C_TWOWAY = '''# 1. Cell means and sizes
print(df.groupby(["age_group", "program"])["pain_w12"].agg(["size", "mean"]).round(1))

# 2. Two-way table (type II sums of squares) and partial eta squared
model2 = smf.ols("pain_w12 ~ C(program) * C(age_group)", df).fit()
table2 = sm.stats.anova_lm(model2, typ=2)
print(table2.round(4))
for source in table2.index[:-1]:
    print(source, ": partial eta squared", round(table2["sum_sq"][source] / (table2["sum_sq"][source] + table2["sum_sq"]["Residual"]), 3))

# 3. Simple effects: a one-way analysis within each age group
for age in ("under65", "65plus"):
    part = df[df["age_group"] == age]
    result = stats.f_oneway(part[part["program"] == "land"]["pain_w12"], part[part["program"] == "water"]["pain_w12"], part[part["program"] == "home"]["pain_w12"])
    print(age, ": n =", len(part), "; F =", round(result.statistic, 2), "; p =", round(result.pvalue, 5))
'''

C_REPEAT = '''# 1. Mean pain at each week and the partition of the within-patient variation
weeks = ["pain_w0", "pain_w4", "pain_w8", "pain_w12"]
Y = df[weeks].values
N, k = Y.shape
grand_y = Y.mean()
print("Mean pain by week:", np.round(Y.mean(axis=0), 2).tolist())
ss_within_patients = ((Y - Y.mean(axis=1, keepdims=True)) ** 2).sum()
ss_time = N * ((Y.mean(axis=0) - grand_y) ** 2).sum()
ss_error = ss_within_patients - ss_time
f_time = (ss_time / (k - 1)) / (ss_error / ((N - 1) * (k - 1)))
print("SS time:", round(ss_time, 1), "; SS error:", round(ss_error, 1), "; F =", round(f_time, 2), "; degrees of freedom", k - 1, (N - 1) * (k - 1), "; p =", stats.f.sf(f_time, k - 1, (N - 1) * (k - 1)))

# 2. Covariance of the weeks and Mauchly's test of sphericity (Helmert contrasts)
S = np.cov(Y.T)
print("Variances by week:", np.round(np.diag(S), 1).tolist())
H = np.zeros((k - 1, k))
for i in range(1, k):
    H[i - 1, :i] = 1
    H[i - 1, i] = -i
    H[i - 1] = H[i - 1] / np.linalg.norm(H[i - 1])
Sy = H @ S @ H.T
W = np.linalg.det(Sy) / (np.trace(Sy) / (k - 1)) ** (k - 1)
chi2 = -(N - 1) * (1 - (2 * (k - 1) ** 2 + (k - 1) + 2) / (6 * (k - 1) * (N - 1))) * np.log(W)
print("Mauchly W =", round(W, 3), "; chi-square =", round(chi2, 2), "; degrees of freedom", k * (k - 1) // 2 - 1, "; p =", stats.chi2.sf(chi2, k * (k - 1) // 2 - 1))

# 3. Greenhouse-Geisser and Huynh-Feldt epsilons and the corrected test
eps_gg = np.trace(Sy) ** 2 / ((k - 1) * np.trace(Sy @ Sy))
eps_hf = min(1, (N * (k - 1) * eps_gg - 2) / ((k - 1) * (N - 1 - (k - 1) * eps_gg)))
print("Greenhouse-Geisser epsilon:", round(eps_gg, 3), "; Huynh-Feldt:", round(eps_hf, 3), "; corrected degrees of freedom", round((k - 1) * eps_gg, 2), round((N - 1) * (k - 1) * eps_gg, 1), "; p =", stats.f.sf(f_time, (k - 1) * eps_gg, (N - 1) * (k - 1) * eps_gg))

# 4. Time by program interaction (mixed design)
ss_tg = 0
for program in programs:
    mask = (df["program"] == program).values
    gm_program = Y[mask].mean()
    for t in range(k):
        ss_tg = ss_tg + mask.sum() * (Y[mask][:, t].mean() - gm_program - Y[:, t].mean() + grand_y) ** 2
df_tg = (k - 1) * 2
df_err = (N - 3) * (k - 1)
f_tg = (ss_tg / df_tg) / ((ss_error - ss_tg) / df_err)
print("Time by program: F =", round(f_tg, 2), "; degrees of freedom", df_tg, df_err, "; p =", stats.f.sf(f_tg, df_tg, df_err))
print(df.groupby("program")[weeks].mean().round(1))

# 5. Mixed design: epsilon from the covariance after removing each program's mean profile
Rmat = Y.astype(float)
for program in programs:
    mask = (df["program"] == program).values
    Rmat[mask] = Y[mask] - Y[mask].mean(axis=0)
Sy_mixed = H @ (Rmat.T @ Rmat / (N - 3)) @ H.T
eps_mixed = np.trace(Sy_mixed) ** 2 / ((k - 1) * np.trace(Sy_mixed @ Sy_mixed))
print("Mixed epsilon:", round(eps_mixed, 3), "; corrected degrees of freedom", round(df_tg * eps_mixed, 2), round(df_err * eps_mixed, 1), "; p =", stats.f.sf(f_tg, df_tg * eps_mixed, df_err * eps_mixed))
print("Correlations between weeks:", np.round(np.corrcoef(Y.T)[np.triu_indices(k, 1)], 2).tolist())

# 6. A summary measure: change from week 0 to week 12
change = df["pain_w0"] - df["pain_w12"]
print("Mean change:", round(change.mean(), 2), "; paired t =", round(stats.ttest_rel(df["pain_w0"], df["pain_w12"]).statistic, 2))
'''

C_POWER = '''# 1. Power of the F test for a medium effect, f = 0.25, with 180 patients and three groups
f_crit = stats.f.ppf(0.95, 2, 177)
lam = 0.25 ** 2 * 180
print("Noncentrality:", lam, "; power:", round(stats.ncf.sf(f_crit, 2, 177, lam), 3))

# 2. Total sample size for 80% power for small, medium, and large effects
analysis = FTestAnovaPower()
for f_effect in (0.10, 0.25, 0.40):
    total = ceil(analysis.solve_power(effect_size=f_effect, alpha=0.05, power=0.8, k_groups=3))
    print("f =", f_effect, ": total patients", total, "; equal groups:", 3 * ceil(total / 3))
'''

EX1 = '''# 1. The first ten patients of each program
ten = {}
for program in programs:
    ten[program] = df[df["program"] == program]["pain_w12"].values[:10]
all_ten = np.concatenate([ten[p] for p in programs])
g10 = all_ten.mean()
b10 = sum(10 * (ten[p].mean() - g10) ** 2 for p in programs)
w10 = sum(((ten[p] - ten[p].mean()) ** 2).sum() for p in programs)
t10 = ((all_ten - g10) ** 2).sum()
f10 = (b10 / 2) / (w10 / 27)
print("SS between:", round(b10, 1), "; within:", round(w10, 1), "; total:", round(t10, 1), "; sum:", round(b10 + w10, 1), "; F =", round(f10, 3), "; p =", round(stats.f.sf(f10, 2, 27), 4))
'''
EX2 = '''# 1. The ANOVA table for pain at week 4
table4 = sm.stats.anova_lm(smf.ols("pain_w4 ~ C(program)", df).fit(), typ=2)
print(table4.round(4))
ssb4 = table4["sum_sq"]["C(program)"]
ssw4 = table4["sum_sq"]["Residual"]
print("Eta squared:", round(ssb4 / (ssb4 + ssw4), 4), "; omega squared:", round((ssb4 - 2 * ssw4 / 177) / (ssb4 + ssw4 + ssw4 / 177), 4))
'''
EX3 = '''# 1. Land and water only: F equals t squared
res_t = stats.ttest_ind(groups["land"], groups["water"])
res_f = stats.f_oneway(groups["land"], groups["water"])
print("t =", round(res_t.statistic, 3), "; t squared =", round(res_t.statistic ** 2, 3), "; F =", round(res_f.statistic, 3), "; p-values:", round(res_t.pvalue, 5), round(res_f.pvalue, 5))
'''
EX4 = '''# 1. Pain at week 8: Levene, classical F, and Welch F
g8 = [df[df["program"] == p]["pain_w8"].values for p in programs]
print("Levene (mean): p =", round(stats.levene(*g8, center="mean").pvalue, 4), "; (median): p =", round(stats.levene(*g8, center="median").pvalue, 4))
print("Classical F =", round(stats.f_oneway(*g8).statistic, 3), "; p =", round(stats.f_oneway(*g8).pvalue, 5))
w8 = anova_oneway(g8, use_var="unequal", welch_correction=True)
print("Welch F =", round(w8.statistic, 3), "; degrees of freedom", round(w8.df_denom, 1), "; p =", round(w8.pvalue, 5), "; standard deviations:", [round(g.std(ddof=1), 2) for g in g8])
'''
EX5 = '''# 1. Five groups of 30 with equal means (2,000 trials): some pair significant, F, and Tukey
rng = np.random.default_rng(16)
any_pair = 0
any_f = 0
any_tukey = 0
for repetition in range(2000):
    s = [rng.normal(0, 14.3, 30) for g in range(5)]
    pair_p = []
    for i in range(5):
        for j in range(i + 1, 5):
            pair_p.append(stats.ttest_ind(s[i], s[j]).pvalue)
    any_pair = any_pair + (min(pair_p) < 0.05)
    any_f = any_f + (stats.f_oneway(*s).pvalue < 0.05)
    tukey_result = stats.tukey_hsd(*s)
    any_tukey = any_tukey + (tukey_result.pvalue[np.triu_indices(5, 1)].min() < 0.05)
print("Some pair significant:", round(100 * any_pair / 2000, 1), "%; F:", round(100 * any_f / 2000, 1), "%; Tukey:", round(100 * any_tukey / 2000, 1), "%")
'''
EX6 = '''# 1. Pain at week 8: Tukey intervals, Bonferroni and Holm
tukey8 = pairwise_tukeyhsd(df["pain_w8"], df["program"])
print(tukey8.summary())
ms8 = sm.stats.anova_lm(smf.ols("pain_w8 ~ C(program)", df).fit(), typ=2)["sum_sq"]["Residual"] / 177
raw8 = []
for a, b in (("water", "land"), ("water", "home"), ("land", "home")):
    ga = df[df["program"] == a]["pain_w8"]
    gb = df[df["program"] == b]["pain_w8"]
    raw8.append(2 * stats.t.sf(abs((ga.mean() - gb.mean()) / sqrt(ms8 * (1 / len(ga) + 1 / len(gb)))), 177))
order8 = np.argsort(raw8)
holm8 = [0, 0, 0]
running = 0
for rank, i in enumerate(order8):
    running = max(running, min(1, (3 - rank) * raw8[i]))
    holm8[i] = running
print("Raw p:", np.round(raw8, 5), "; Bonferroni:", np.round(np.minimum(1, 3 * np.array(raw8)), 5), "; Holm:", np.round(holm8, 5))
'''
EX7 = '''# 1. Dunnett with land as the control, compared with Tukey for the same pairs
dun2 = stats.dunnett(groups["water"], groups["home"], control=groups["land"])
print("Dunnett p-values (water, home):", np.round(dun2.pvalue, 5), "; lower limits:", np.round(dun2.confidence_interval().low, 2), "; upper limits:", np.round(dun2.confidence_interval().high, 2))
print("Tukey intervals for the same pairs (water - land, land - home):", "(-13.32, -1.53) and (-11.22, 1.46)")
'''
EX8 = '''# 1. Planned contrast: water against the average of land and home
con2 = groups["water"].mean() - (groups["land"].mean() + groups["home"].mean()) / 2
se2 = sqrt(ms_within * (1 / 62 + 0.25 / 70 + 0.25 / 48))
m2 = stats.t.ppf(0.975, 177) * se2
print("Contrast:", round(con2, 2), "; standard error:", round(se2, 2), "; t =", round(con2 / se2, 2), "; p =", round(2 * stats.t.sf(abs(con2 / se2), 177), 6), "; 95% CI", round(con2 - m2, 2), "to", round(con2 + m2, 2))
'''
EX9 = '''# 1. Effect sizes for pain at week 8
tab8 = sm.stats.anova_lm(smf.ols("pain_w8 ~ C(program)", df).fit(), typ=2)
sb8 = tab8["sum_sq"]["C(program)"]
sw8 = tab8["sum_sq"]["Residual"]
print("Eta squared:", round(sb8 / (sb8 + sw8), 3), "; omega squared:", round((sb8 - 2 * sw8 / 177) / (sb8 + sw8 + sw8 / 177), 3), "; Cohen's f:", round(sqrt(sb8 / sw8), 3))
'''
EX10 = '''# 1. Two-way analysis of the change in pain (week 0 minus week 12)
df["change"] = df["pain_w0"] - df["pain_w12"]
tab_c = sm.stats.anova_lm(smf.ols("change ~ C(program) * C(age_group)", df).fit(), typ=2)
print(tab_c.round(4))
print(df.groupby(["age_group", "program"])["change"].mean().round(1))
'''
EX11 = '''# 1. Water program only: repeated measures over four weeks
Yw = df[df["program"] == "water"][weeks].values
nw, kw = Yw.shape
ss_w_pat = ((Yw - Yw.mean(axis=1, keepdims=True)) ** 2).sum()
ss_t_w = nw * ((Yw.mean(axis=0) - Yw.mean()) ** 2).sum()
ss_e_w = ss_w_pat - ss_t_w
f_w = (ss_t_w / (kw - 1)) / (ss_e_w / ((nw - 1) * (kw - 1)))
Sw = np.cov(Yw.T)
Syw = H @ Sw @ H.T
Ww = np.linalg.det(Syw) / (np.trace(Syw) / (kw - 1)) ** (kw - 1)
chi_w = -(nw - 1) * (1 - (2 * (kw - 1) ** 2 + (kw - 1) + 2) / (6 * (kw - 1) * (nw - 1))) * np.log(Ww)
eps_w = np.trace(Syw) ** 2 / ((kw - 1) * np.trace(Syw @ Syw))
print("Water: n =", nw, "; means", np.round(Yw.mean(axis=0), 1).tolist(), "; F =", round(f_w, 2), "; p =", stats.f.sf(f_w, kw - 1, (nw - 1) * (kw - 1)))
print("Mauchly W =", round(Ww, 3), "; p =", round(stats.chi2.sf(chi_w, 5), 4), "; Greenhouse-Geisser epsilon:", round(eps_w, 3), "; corrected p =", stats.f.sf(f_w, (kw - 1) * eps_w, (nw - 1) * (kw - 1) * eps_w))
'''
EX12 = '''# 1. Power for several f with 180 patients, and total sample size for 80% and 90% power
for f_effect in (0.15, 0.25, 0.35):
    lam_f = f_effect ** 2 * 180
    print("f =", f_effect, ": power with 180 patients", round(stats.ncf.sf(f_crit, 2, 177, lam_f), 3), "; total for 80%:", ceil(analysis.solve_power(effect_size=f_effect, alpha=0.05, power=0.8, k_groups=3)), "; for 90%:", ceil(analysis.solve_power(effect_size=f_effect, alpha=0.05, power=0.9, k_groups=3)))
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

    sec("15.1", "Introduction: the data", "Introdução: os dados")
    cell(LOAD)
    plan = [
     ("15.2", "Why not several t-tests", "Por que não vários testes t", C_MULTI, "Why not compare the programs two by two with three t-tests?", "Por que não comparar os programas dois a dois com três testes t?"),
     ("15.3", "The partition of the total sum of squares", "A partição da soma de quadrados total", C_PART, "Do the programs differ in pain at week 12?", "Os programas diferem na dor na semana 12?"),
     ("15.4", "Mean squares, degrees of freedom, and the F statistic", "Quadrados médios, graus de liberdade e a estatística F", C_F, "Is that share more than chance would produce?", "Essa parcela é mais do que o acaso produziria?"),
     ("15.5", "The analysis of variance table on the 180 patients", "A tabela da análise de variância nos 180 pacientes", C_TABLE, "Do the programs differ in pain at week 12 in the whole trial?", "Os programas diferem na dor na semana 12 no ensaio inteiro?"),
     ("15.6", "Assumptions: independence, normality, and equal variances", "Pressupostos: independência, normalidade e variâncias iguais", C_ASSUME, "Can the test be trusted when the home group varies more than the others?", "O teste é confiável quando o grupo domiciliar varia mais que os outros?"),
     ("15.7", "Planned contrasts and post hoc comparisons", "Contrastes planejados e comparações post hoc", C_POSTHOC, "Which programs differ, and by how much?", "Quais programas diferem, e em quanto?"),
     ("15.8", "Effect size: eta squared, omega squared, and Cohen's f", "Tamanho de efeito: eta quadrado, ômega quadrado e f de Cohen", C_EFFECT, "How large is the effect of the program?", "Qual é o tamanho do efeito do programa?"),
     ("15.9", "Two-way analysis of variance and interaction", "Análise de variância de duas vias e interação", C_TWOWAY, "Does the effect of the program depend on the age group?", "O efeito do programa depende da faixa etária?"),
     ("15.10", "Repeated-measures analysis of variance", "Análise de variância de medidas repetidas", C_REPEAT, "How does pain change over the weeks in the same patients?", "Como a dor muda ao longo das semanas nos mesmos pacientes?"),
     ("15.11", "Sample size and power for several groups", "Tamanho da amostra e poder para vários grupos", C_POWER, "How many patients are needed to detect a medium effect?", "Quantos pacientes são necessários para detectar um efeito médio?"),
    ]
    for num, te, tp, c, qe, qp in plan:
        sec(num, te, tp, qe, qp)
        cell(c)
    exs = [("Sums of squares by hand", "Somas de quadrados à mão", EX1), ("ANOVA table at week 4", "Tabela da ANOVA na semana 4", EX2),
           ("F equals t squared", "F é igual a t ao quadrado", EX3), ("Levene and Welch at week 8", "Levene e Welch na semana 8", EX4),
           ("Five groups: false positives", "Cinco grupos: falsos positivos", EX5), ("Tukey, Bonferroni, and Holm at week 8", "Tukey, Bonferroni e Holm na semana 8", EX6),
           ("Dunnett against land", "Dunnett contra o solo", EX7), ("A planned contrast for water", "Um contraste planejado para a água", EX8),
           ("Effect sizes at week 8", "Tamanhos de efeito na semana 8", EX9), ("Two-way analysis of the change", "Análise de duas vias da variação", EX10),
           ("Repeated measures in the water program", "Medidas repetidas no programa na água", EX11), ("Power and sample size", "Poder e tamanho da amostra", EX12)]
    return S, [(i + 1, T(a, b), code(c)) for i, (a, b, c) in enumerate(exs)]
