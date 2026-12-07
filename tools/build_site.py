"""Execute every chapter notebook and export it to docs/<chapter>.html, then rebuild docs/index.html.

Run from the repository root:  python tools/build_site.py
"""
from pathlib import Path
import html
import nbformat
from nbconvert import HTMLExporter
from nbconvert.preprocessors import ExecutePreprocessor

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
CHAPTERS = [
    ("ch02_en", "en", "Chapter 2", "Populations, Samples, and Data",
     "Case: the manager of a 500-bed hospital audits a sample of the January discharges to home to see how often discharge is delayed.", "chapters/ch02/ch02_populations_samples_data_en.ipynb"),
    ("ch03_en", "en", "Chapter 3", "Variables and Measurement Scales",
     "Case: an attending physician starts the morning shift of an adult emergency department and reads a triage log of 200 visits.", "chapters/ch03/ch03_variables_scales_en.ipynb"),
    ("ch04_en", "en", "Chapter 4", "Describing One Variable",
     "Case: an author describes a cohort of 300 adults admitted with community-acquired pneumonia for the first table of a manuscript.", "chapters/ch04/ch04_describing_one_variable_en.ipynb"),
    ("ch05_en", "en", "Chapter 5", "Measures of Frequency in Health",
     "Case: the health department of a municipality of 200,000 inhabitants checks the headline numbers of its annual report.", "chapters/ch05/ch05_measures_of_frequency_en.ipynb"),
    ("ch06_en", "en", "Chapter 6", "Describing Two Variables",
     "Case: the medical director of an emergency department studies one month of the triage log: arrival route, triage level, admission, and waiting.", "chapters/ch06/ch06_describing_two_variables_en.ipynb"),
    ("ch07_en", "en", "Chapter 7", "Measures of Association and Impact in Health",
     "Case: a research fellow checks the draft of an abstract from a register of 2,400 elective-surgery patients: diabetes, smoking, a decolonization bundle, and infection.", "chapters/ch07/ch07_association_and_impact_en.ipynb"),
    ("ch08_en", "en", "Chapter 8", "Observational Study Design in Health",
     "Case: the quality directorate of a network of twelve hospitals asks which study would show that a preoperative bundle lowers surgical-site infection.", "chapters/ch08/ch08_observational_designs_en.ipynb"),
    ("ch09_en", "en", "Chapter 9", "Evaluating Diagnostic Tests and Screening",
     "Case: a twelve-hospital network evaluates a rapid wound assay for surgical-site infection, from sensitivity and ROC curves to screening and thresholds.", "chapters/ch09/ch09_diagnostic_tests_en.ipynb"),
    ("ch10_en", "en", "Chapter 10", "Experimental and Quasi-Experimental Designs in Health",
     "Case: a hypertension service with ten clinics decides whether to offer a single pill instead of separate tablets.", "chapters/ch10/ch10_experimental_designs_en.ipynb"),
    ("ch11_en", "en", "Chapter 11", "Probability: The Language of Uncertainty",
     "Case: the infection-control committee of a public maternity unit reviews a register of 5,000 deliveries.", "chapters/ch11/ch11_probability_en.ipynb"),
    ("ch12_en", "en", "Chapter 12", "Random Variables and Distributions",
     "Case: the director of a city's emergency call center studies 90 days of calls: counts per hour, ambulances, and waits.", "chapters/ch12/ch12_random_variables_en.ipynb"),
    ("ch11_pt", "pt", "Capítulo 11", "Probabilidade: a linguagem da incerteza",
     "Caso: o comitê de controle de infecção de uma maternidade pública revisa um registro de 5.000 partos.", "chapters/ch11/ch11_probabilidade_pt.ipynb"),
    ("ch13_en", "en", "Chapter 13", "Sampling and Estimation",
     "Case: a health department draws a sample of schoolchildren for an oral-health survey, from a list of 14,299 children in 48 schools.", "chapters/ch13/ch13_sampling_estimation_en.ipynb"),
    ("ch14_en", "en", "Chapter 14", "Hypothesis Testing: Logic and the Standard Tests",
     "Case: the quality committee of a two-hospital surgery department tests its targets on a registry of 800 operated patients.", "chapters/ch14/ch14_hypothesis_testing_en.ipynb"),
    ("ch15_en", "en", "Chapter 15", "The Meaning of a P-Value: Intervals, Noninferiority, and Interim Analyses",
     "Case: a hospital network's stewardship committee reads a randomized trial of 7 versus 14 days of antibiotics in 1,200 patients.", "chapters/ch15/ch15_pvalue_meaning_en.ipynb"),
    ("ch16_en", "en", "Chapter 16", "Comparing Several Groups: Analysis of Variance",
     "Case: a physiotherapy service compares three exercise programs for knee osteoarthritis in 180 adults.", "chapters/ch16/ch16_anova_en.ipynb"),
    ("ch17_en", "en", "Chapter 17", "When Assumptions Fail: Non-Parametric Tests",
     "Case: a hospital network's diabetes unit evaluates an education program in 120 adults with type 2 diabetes in three clinics.", "chapters/ch17/ch17_nonparametric_en.ipynb"),
]
PARTS = {"en": ("Part A. The case", "Part B. Exercise solutions", "#Part-A.-The-case", "#Part-B.-Exercise-solutions"),
         "pt": ("Parte A. O caso", "Parte B. Soluções dos exercícios", "#Parte-A.-O-caso", "#Parte-B.-Solu%C3%A7%C3%B5es-dos-exerc%C3%ADcios")}

NAV_CSS = """
<style>
.vol-bar{position:sticky;top:0;z-index:50;background:#1f2933;color:#fff;font:14px/1.4 -apple-system,Segoe UI,Helvetica,Arial,sans-serif;
 padding:10px 24px;display:flex;gap:22px;align-items:center;flex-wrap:wrap}
.vol-bar a{color:#cfe3ff;text-decoration:none}.vol-bar a:hover{text-decoration:underline}
.vol-bar .grow{flex:1}
.jp-Notebook{max-width:980px;margin:0 auto}
</style>"""

def bar(title, lang):
    a, b, ha, hb = PARTS[lang]
    return (f'<div class="vol-bar"><a href="index.html"><b>Volume 1</b></a><span>{html.escape(title)}</span><span class="grow"></span>'
            f'<a href="{ha}">{a}</a><a href="{hb}">{b}</a></div>')

def build(ch, lang, label, title, blurb, rel):
    nb_path = ROOT / rel
    nb = nbformat.read(nb_path, as_version=4)
    ep = ExecutePreprocessor(timeout=300, kernel_name="python3")
    ep.preprocess(nb, {"metadata": {"path": str(nb_path.parent)}})
    nbformat.write(nb, nb_path)                       # keep outputs in the committed notebook
    body, _ = HTMLExporter(template_name="lab").from_notebook_node(nb)
    body = body.replace("</head>", NAV_CSS + "</head>", 1)
    body = body.replace('<html lang="en"', f'<html lang="{lang}"', 1)
    import re
    body = re.sub(r"<title>.*?</title>", f"<title>{html.escape(label)}. {html.escape(title)}</title>", body, count=1, flags=re.S)
    body = body.replace("<body", "<body", 1)
    i = body.find(">", body.find("<body")) + 1
    body = body[:i] + bar(f"{label}. {title}", lang) + body[i:]
    (DOCS / f"{ch}.html").write_text(body, encoding="utf-8")
    print("built", ch)

def index():
    items = "".join(
        f'<li><a href="{ch}.html"><b>{html.escape(label)}. {html.escape(title)}</b></a><br><span>{html.escape(blurb)}</span></li>'
        for ch, lang, label, title, blurb, rel in CHAPTERS)
    if LANG == "pt":
        head = "Fundamentos da Análise de Dados em Saúde"
        sub = "Dados, Delineamento de Estudos, Probabilidade e Inferência Clássica · Volume 1 · cadernos complementares"
        blurb = "Cadernos complementares ao livro (não o reproduzem): a Parte A percorre o caso do capítulo; a Parte B traz o código e o resultado de cada exercício. Todos os dados são sintéticos."
        foot = "Novos capítulos serão acrescentados à medida que ficarem prontos. Cada capítulo é autônomo: lê apenas os próprios dados."
        doc_lang, doc_title = "pt", "Fundamentos da Análise de Dados em Saúde, Volume 1: cadernos complementares"
    else:
        head = "Foundations of Data Analysis in Health"
        sub = "Data, Study Design, Probability, and Classical Inference · Volume 1 · companion notebooks"
        blurb = "Companion notebooks to the book (they do not reproduce it): Part A follows the chapter's case, Part B gives the code and result of each exercise. All data are synthetic."
        foot = "More chapters will be added as they are finished. Each chapter is self-contained: it reads only its own data."
        doc_lang, doc_title = "en", "Foundations of Data Analysis in Health, Volume 1: companion notebooks"
    page = f"""<!DOCTYPE html><html lang="{doc_lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{doc_title}</title>
<style>body{{font:16px/1.55 -apple-system,Segoe UI,Helvetica,Arial,sans-serif;max-width:760px;margin:40px auto;padding:0 20px;color:#1f2933}}
h1{{font-size:26px;margin-bottom:4px}}li{{margin:16px 0}}a{{color:#0b5cad}}p.s{{color:#52606d}}</style></head><body>
<h1>{head}</h1><p class="s">{sub}</p>
<p class="s">{blurb}</p>
<ul>{items}</ul>
<p class="s">{foot}</p></body></html>"""
    (DOCS / "index.html").write_text(page, encoding="utf-8")

LANG = (Path(__file__).resolve().parent / "LANG").read_text().strip()
CHAPTERS = [c for c in CHAPTERS if c[1] == LANG]

if __name__ == "__main__":
    DOCS.mkdir(exist_ok=True)
    (DOCS / ".nojekyll").write_text("")
    for c in CHAPTERS:
        build(*c)
    index()
