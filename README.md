# Foundations of Data Analysis in Health, Volume 1: companion notebooks

*Data, Study Design, Probability, and Classical Inference.* Part of the work **Data Science and Artificial Intelligence in Health**.

Companion notebooks to the book, one per chapter (English edition). They **do not reproduce the book**: definitions, derivations, and explanations stay in the book. Each notebook runs from the first cell to the last and has two parts:

- **Part A. The case**: the chapter's single case, with the calculations and figures.
- **Part B. Exercise solutions**: the code and numeric result for each chapter exercise (statements are in the book).

All data are **synthetic**; no real patients appear. Each chapter is self-contained and reads only its own data.

## Chapters

| Chapter | Case | Notebooks | Pages |
|---|---|---|---|
| 1. Populations, Samples, and Data | Hospital with 500 beds: audit of a sample of the January discharges to home | `chapters/ch01/ch01_populations_samples_data_en.ipynb` | `docs/ch01_en.html` |
| 2. Variables and Measurement Scales | Adult emergency department: triage log of 200 visits | `chapters/ch02/ch02_variables_scales_en.ipynb` | `docs/ch02_en.html` |
| 3. Describing One Variable | Cohort of 300 adults admitted with pneumonia: describing the sample | `chapters/ch03/ch03_describing_one_variable_en.ipynb` | `docs/ch03_en.html` |
| 4. Measures of Frequency in Health | Municipality of 200,000 inhabitants: the annual report of the health department | `chapters/ch04/ch04_measures_of_frequency_en.ipynb` | `docs/ch04_en.html` |
| 5. Describing Two Variables | Emergency department: one month of the triage log, 1,263 visits | `chapters/ch05/ch05_describing_two_variables_en.ipynb` | `docs/ch05_en.html` |
| 6. Measures of Association and Impact in Health | Register of 2,400 elective-surgery patients: diabetes, smoking, a decolonization bundle, infection | `chapters/ch06/ch06_association_and_impact_en.ipynb` | `docs/ch06_en.html` |
| 7. Observational Study Design in Health | Network of twelve hospitals: 24,000 operations, a preoperative bundle, and surgical-site infection | `chapters/ch07/ch07_observational_designs_en.ipynb` | `docs/ch07_en.html` |
| 8. Evaluating Diagnostic Tests and Screening | Twelve-hospital network: a rapid wound assay for surgical-site infection, 1,200 follow-up visits | `chapters/ch08/ch08_diagnostic_tests_en.ipynb` | `docs/ch08_en.html` |
| 9. Experimental and Quasi-Experimental Designs in Health | Hypertension service with ten clinics: single pill versus separate tablets | `chapters/ch09/ch09_experimental_designs_en.ipynb` | `docs/ch09_en.html` |
| 10. Probability: The Language of Uncertainty | Infection-control committee of a public maternity unit, 5,000 deliveries | `chapters/ch10/ch10_probability_en.ipynb` | `docs/ch10_en.html` |
| 11. Random Variables and Distributions | City emergency call center: 90 days of calls, counts per hour, ambulances, and waits | `chapters/ch11/ch11_random_variables_en.ipynb` | `docs/ch11_en.html` |
| 12. Sampling and Estimation | Health department surveys schoolchildren for oral health: a list of 14,299 children in 48 schools | `chapters/ch12/ch12_sampling_estimation_en.ipynb` | `docs/ch12_en.html` |
| 13. Hypothesis Testing: Logic and the Standard Tests | Quality committee of a two-hospital surgery department: 800 operated patients, targets for stay and readmission | `chapters/ch13/ch13_hypothesis_testing_en.ipynb` | `docs/ch13_en.html` |
| 14. The Meaning of a P-Value: Intervals, Noninferiority, and Interim Analyses | Antimicrobial stewardship committee of a hospital network: a randomized trial of 7 versus 14 days of antibiotics in 1,200 patients | `chapters/ch14/ch14_pvalue_meaning_en.ipynb` | `docs/ch14_en.html` |
| 15. Comparing Several Groups: Analysis of Variance | Physiotherapy service: a randomized trial of three exercise programs for knee osteoarthritis in 180 adults | `chapters/ch15/ch15_anova_en.ipynb` | `docs/ch15_en.html` |
| 16. When Assumptions Fail: Non-Parametric Tests | Diabetes unit of a hospital network: a randomized trial of an education program in 120 adults with type 2 diabetes in three clinics | `chapters/ch16/ch16_nonparametric_en.ipynb` | `docs/ch16_en.html` |

## Layout

```
chapters/chNN/           notebook, data/, generate_data.py (everything the chapter needs)
docs/                    HTML pages (index.html + one page per chapter), ready for GitHub Pages
tools/                   build_chNN_notebook.py (writes the notebook), build_site.py (runs it, exports HTML), LANG
tests/                   test_chNN.py (checks the numbers quoted in the text against the data)
```

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
(cd chapters/ch10 && jupyter lab ch10_probability_en.ipynb)      # or open the notebook in VS Code
```

Rebuild the pages: `python tools/build_ch10_notebook.py && python tools/build_site.py`. Check the numbers: `python tests/test_ch10.py`.

## Revision

The Chapter 10 notebook follows the revised chapter of 2026-11-13 (maternity register with four columns and six committee questions).

## Notes

The data are synthetic and the values are for teaching purposes only; they have no correlation with the real world. Nothing here is a clinical recommendation or an estimate for a real unit.

## Online

Pages: https://marcelosilva2604.github.io/data-science-ml-ai-in-health-volume-1/ · Repository: https://github.com/marcelosilva2604/data-science-ml-ai-in-health-volume-1

**The repository name and the `main` branch are printed in the book's QR codes. Do not rename, move, or delete them.** If the pages move (for example to the publisher's site), update the links in this README; the QR codes keep pointing here.
