"""Build the Chapter 16 companion notebook (one language per repository, see tools/LANG).

Companion, not the book: code and numeric results only. The explanations live in the book. One code cell per book
section that has a calculation (headed by the book's own number and title), then one cell per exercise that needs code.
Run from the repository root:  python tools/build_ch16_notebook.py
"""
from pathlib import Path
import sys
import nbformat as nbf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch16_cells import cells as all_cells

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "chapters" / "ch16"
FILES = {"en": "ch16_anova_en.ipynb", "pt": "ch16_anova_pt.ipynb"}

HEAD = {
 "en": """# Chapter 16 · Comparing Several Groups: Analysis of Variance: companion notebook
*Data Science and Artificial Intelligence in Health, Volume 1*

> **This notebook accompanies the book chapter; it does not reproduce it.** Definitions, derivations, and explanations are in the book. Here you run the calculations on the case and check the numbers. All data are **synthetic**, and the values are for teaching purposes only.

**Part A** follows the chapter's case, a randomized trial of three exercise programs for knee osteoarthritis and the physiotherapy service that reads it, through the service's eight questions. **Part B** gives the code and result of each chapter exercise (statements are in the book). Run the cells in order.

## Part A. The case

**Data.** `data/knee.csv`: 180 rows, one per patient, and seven columns: `patient_id`, `program` (land, water, or home), `age_group` (under65 or 65plus), and the pain score at weeks 0, 4, 8, and 12 (`pain_w0`, `pain_w4`, `pain_w8`, `pain_w12`). Each cell carries the number of the book section it belongs to.""",
 "pt": """# Capítulo 16 · Comparando vários grupos: análise de variância: caderno complementar
*Ciência de Dados e Inteligência Artificial em Saúde, Volume 1*

> **Este caderno acompanha o capítulo do livro; não o reproduz.** Definições, deduções e explicações estão no livro. Aqui você executa os cálculos do caso e confere os números. Todos os dados são **sintéticos** e os valores têm apenas finalidade didática.

A **Parte A** percorre o caso do capítulo, um ensaio randomizado de três programas de exercício para osteoartrite do joelho e o serviço de fisioterapia que o lê, pelas oito perguntas do serviço. A **Parte B** traz o código e o resultado de cada exercício do capítulo (os enunciados estão no livro). Execute as células em ordem.

## Parte A. O caso

**Dados.** `data/knee.csv`: 180 linhas, uma por paciente, e sete colunas: `patient_id`, `program` (land, water ou home), `age_group` (under65 ou 65plus) e o escore de dor nas semanas 0, 4, 8 e 12 (`pain_w0`, `pain_w4`, `pain_w8`, `pain_w12`). Cada célula traz o número da seção do livro a que pertence."""}
FOOT = {"en": "---\n*Synthetic data (seed 16, `generate_data.py`). Teaching values only; nothing here is an estimate for a real service.*",
        "pt": "---\n*Dados sintéticos (semente 16, `generate_data.py`). Valores apenas didáticos; nada aqui é estimativa para um serviço real.*"}


def build(lang):
    cells = []
    md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))
    code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip("\n")))
    md(HEAD[lang])
    part_a, exs = all_cells(lang)
    for kind, text in part_a:
        (md if kind == "md" else code)(text)
    md("## Part B. Exercise solutions" if lang == "en" else "## Parte B. Soluções dos exercícios")
    for k, title, block in exs:
        md(f"### 16.13 {'Exercise' if lang == 'en' else 'Exercício'} {k}. {title}")
        code(block)
    md(FOOT[lang])
    nb = nbf.v4.new_notebook()
    nb.cells = cells
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    out = BASE / FILES[lang]
    nbf.write(nb, out)
    print("wrote", out.name, len(cells), "cells")


if __name__ == "__main__":
    build((Path(__file__).resolve().parent / "LANG").read_text().strip())
