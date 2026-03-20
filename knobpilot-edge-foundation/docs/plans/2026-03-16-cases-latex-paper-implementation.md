# CASES LaTeX Paper Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a compiled IEEE-style LaTeX draft paper from the checked-in SM8750 KnobPilot evidence bundle, including generated figures, artifact-backed tables, and a verified PDF.

**Architecture:** Create a dedicated paper directory under `docs/papers/sm8750_cases_20260316/`, generate figures from existing reports with a helper script, write the paper as a hand-tuned `main.tex` plus `references.bib`, then compile and visually verify the produced PDF. Keep every numeric claim traceable to checked-in reports or verified external sources.

**Tech Stack:** LaTeX (`pdflatex`, `bibtex`), Python figure generation, matplotlib, repository-local JSON/Markdown artifacts.

---

### Task 1: Create the paper scaffold

**Files:**
- Create: `docs/papers/sm8750_cases_20260316/main.tex`
- Create: `docs/papers/sm8750_cases_20260316/references.bib`
- Create: `docs/papers/sm8750_cases_20260316/figures/`

**Step 1: Write the paper shell**
- Add conference-style preamble, title, authors, abstract, section skeleton, table/figure macros, and bibliography wiring.

**Step 2: Add verified references only**
- Include local artifact `@misc` entries and a small number of verified external references for FastVLM, Gemma 3, LiteRT, and WhisperKit.

### Task 2: Generate paper figures from repo evidence

**Files:**
- Create: `scripts/generate_sm8750_cases_latex_figures.py`
- Output: `docs/papers/sm8750_cases_20260316/figures/*.pdf`
- Test: `scripts/tests/test_generate_sm8750_cases_latex_figures.py`

**Step 1: Write the failing tests**
- Verify the generator emits the expected figure files.
- Verify the parsed metrics match the known checked-in artifact values.

**Step 2: Run test to verify it fails**

Run:
```bash
python3 -m unittest scripts.tests.test_generate_sm8750_cases_latex_figures -v
```

Expected: FAIL until the generator exists.

**Step 3: Write minimal implementation**
- Parse the retained report files and render publication-ready PDF figures.

**Step 4: Run test to verify it passes**

Run:
```bash
python3 -m unittest scripts.tests.test_generate_sm8750_cases_latex_figures -v
```

Expected: PASS.

### Task 3: Write the full paper narrative

**Files:**
- Modify: `docs/papers/sm8750_cases_20260316/main.tex`

**Step 1: Fill the sections with checked-in evidence**
- Abstract
- Introduction
- Related work
- Platform and methods
- Bring-up and runtime optimization
- KnobPilot design
- Evaluation
- Limitations and threats to validity
- Conclusion and future work

**Step 2: Keep claims bounded**
- Preserve flat voice cache results, GPU failures, reset-state inconsistency, and dataset-scale limitations.

### Task 4: Compile and verify the PDF

**Files:**
- Output: `docs/papers/sm8750_cases_20260316/main.pdf`

**Step 1: Generate figures**

Run:
```bash
python3 scripts/generate_sm8750_cases_latex_figures.py \
  --output-dir docs/papers/sm8750_cases_20260316/figures
```

**Step 2: Compile**

Run:
```bash
cd docs/papers/sm8750_cases_20260316
pdflatex -interaction=nonstopmode main.tex
bibtex main
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex
```

**Step 3: Render and inspect**

Run:
```bash
mkdir -p tmp/pdfs
pdftoppm -png docs/papers/sm8750_cases_20260316/main.pdf tmp/pdfs/sm8750_cases
```

Expected: clean pagination, readable tables, no clipped figures, no missing references.

### Task 5: Run regression verification

**Files:**
- Test: `scripts/tests/test_generate_sm8750_cases_latex_figures.py`

**Step 1: Run full relevant suites**

Run:
```bash
python3 -m unittest scripts.tests.test_generate_sm8750_cases_latex_figures -v
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s scripts/tests -v
```

Expected: PASS.
