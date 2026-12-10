# Reproducing the results of the cam-ring opener report and talk

Report: `report/main.pdf` (LaTeX source `report/main.tex`, `report/sections/`, `report/references.bib`,
`report/figures/`). Talk: `presentation/deck.pptx` (text and speaker notes in `presentation/outline.md`).
Every number the report and talk quote is traced to a data file and the line of code that writes it in
`provenance/NUMBERS.md`; `provenance/check_numbers.py` recomputes them all and fails if any differs.

All results are already stored in the repository, so the quickest check (step 1) takes seconds and needs no FEA.
Steps 2 to 5 rerun the computations that produced those stored results.

## Environments

| name | what | used for |
|---|---|---|
| `PY` | Python 3.12 with DOLFINx 0.9.0, gmsh 4.15.0, CadQuery 2.7.0, numpy 1.26.4, matplotlib 3.10.9 (conda-forge) | search, FEA, CAD, figures, provenance |
| `DOCS` | Python 3 with python-pptx 1.0.2, Pillow, lxml, PyMuPDF | building and checking the deck |
| Tectonic (or pdflatex + bibtex) | LaTeX | building the report |

The commands below assume, from this folder:

```bash
PY=../fenicsx-sim/env/bin/python
```

```bash
DOCS=../docs-env/bin/python
```

Any environment with those packages works: for example
`conda create -n cam -c conda-forge python=3.12 fenics-dolfinx=0.9 gmsh python-gmsh cadquery=2.7 numpy=1.26 matplotlib`
and `pip install python-pptx pillow lxml pymupdf`. Scripts that need only numpy run with plain `python3`.

## 1. Check every quoted number against the stored results (seconds)

```bash
$PY provenance/check_numbers.py
```

Prints one line per claim (27 claims: value in the data, text in the report or talk, PASS/FAIL) and writes
`provenance/NUMBERS.md`. Exit code 1 on any FAIL. The cap torques are checked against their method with

```bash
python3 lattice-kit/data/datasets/cap_torques.py
```

## 2. The design search and its baselines (minutes, no FEA)

Run from `lattice-kit/`, with `PY=../../fenicsx-sim/env/bin/python`:

| command | result | time |
|---|---|---|
| `$PY design_tool/opener_designer.py design_tool/profiles/search_lotion_h16.json` | the final ring: exhaustive search over 6,397 candidates, `design_tool/out/search_lotion_h16/design.json` | about 70 s |
| `$PY design_tool/opener_designer.py design_tool/profiles/search_dry.json` | the dry ring (friction 0.30, top of the published dry-PLA range), `design_tool/out/search_dry/design.json` | about 4 min |
| `$PY design_tool/study_search.py random` | random-sampling baseline, 20 seeds, `data/study/random_baseline.json` | about 5 min |
| `$PY design_tool/study_search.py ablate` | ablations, `data/study/ablations.json` | about 10 min |
| `$PY design_tool/study_search.py sensitivity` | sim-to-real sensitivity of the built ring, `data/study/sensitivity_h16.json` | about 1 min |
| `$PY design_tool/friction_robust.py 0.10 --save` (also 0.08, 0.11, 0.125, 0.15, 0.18) | friction-robust rings, `data/study/robust_mu_*.json` | about 1 min each |
| `python3 sim/lubrication/regime.py` | lubrication regime of the lobe on a lotion-covered cap (432 cases), `data/study/lubrication_regime.json` | seconds |
| `$PY design_tool/derived_numbers.py` | derived numbers (law vs FEA, R-only fit, FEA run time, comparison), `data/study/derived_numbers.json` | seconds |
| `$PY sim/twist_grip/cam_search_compare.py` | search vs BO vs LLM comparison, `data/study/search_compare.json` and its figure | seconds |

Note on the final ring: the stored `design.json` is the ring that was built and checked by FEA, with a 15.4 mm
set-A lobe body. The same search, rerun with the current contact law, centres set A at 15.5 mm; 15.4 mm lies
inside the allowed window (15.01 to 16.0 mm), and the lobe counts, sets, served caps and pushes are the same
(this is recorded in the `contact_law_note` field of `design.json`). Rerunning the first command overwrites the
stored file; keep a copy if you want to compare.

## 3. FEA checks of the designed rings (an hour or more)

From `lattice-kit/sim/twist_grip/`, with `PY=../../../../fenicsx-sim/env/bin/python`:

```bash
$PY cam_fea_check.py ../../design_tool/out/search_lotion_h16/design.json 4
```

```bash
$PY cam_fea_check.py ../../design_tool/out/robust_mu_0.100/design.json 4
$PY cam_fea_check.py ../../design_tool/out/search_dry/design.json 11      # dry ring, 11 caps, about 10 min
```

Each writes `fea_check.json` next to the design (lock, T/N and torque at first yield for every served cap). One
contact-FEA run takes 443 to 898 s on one core; the last argument is the number of parallel workers.

The contact law that the search uses is fitted (in `design_tool/opener_designer.py`, `contact_fit()`) to the
281 stored FEA runs: `sim/twist_grip/cam_fea_results.json` and `cam_fea_design*_results.json` (from `cam_fea.py`
and `cam_fea_design.py`), the three lotion search logs `cam_bo_lotion_evals.csv`, `cam_llm_lotion_evals.csv`,
`cam_lotion_sets_evals.csv` (from `cam_bo_lotion.py`, `cam_llm_lotion.py`, `cam_lotion_sets.py`), and the
`fea_check.json` files of the designed rings. Rerunning all of these takes days of CPU time; the stored files are
the ones the law and the report use.

## 4. CAD of the ring

From `lattice-kit/`:

```bash
$PY design_tool/opener_designer.py design_tool/profiles/search_lotion_h16.json --cad
```

```bash
$PY cad/check_ring_assembly.py design_tool/out/search_lotion_h16
```

The first writes STEP and STL files of the plates and the three lobe sets next to `design.json`; the second
checks the printed parts for interference (lobe vs lobe, plates, posts, cap) at every served cap and writes
`assembly_check.json`. As in step 2, the first command rewrites `design.json` (set A at 15.5 mm).

## 5. Figures, report and talk

From this folder:

```bash
$PY report/experiments/make_figures.py
```

```bash
$PY presentation/make_slide_figs.py
```

```bash
cd report && tectonic main.tex
```

```bash
$DOCS tools/build_deck.py presentation/outline.md presentation/deck.pptx
$DOCS presentation/add_title_notes.py presentation/outline.md presentation/deck.pptx   # title-slide speaker notes
```

`make_figures.py` writes `report/figures/*.pdf` and `make_slide_figs.py` writes `presentation/figures/*.png`,
both from the stored data only. With pdflatex instead of Tectonic: `pdflatex main`, `bibtex main`, `pdflatex main`,
`pdflatex main`. `tools/build_deck.py` (with `tools/slidefig.py`) is the course's deck builder, included in the
submission ZIP; it turns the outline, figures and speaker notes into the .pptx.

## Folder map

```
report/              LaTeX source, bibliography, figures, compiled PDF
presentation/        deck.pptx, outline.md (slide text and notes), slide figures and their script
provenance/          check_numbers.py (every quoted number vs its data file) and NUMBERS.md (its output)
lattice-kit/
  design_tool/       opener_designer.py (search, contact law, CAD), study_search.py, friction_robust.py,
                     derived_numbers.py, profiles/, out/ (designs, CAD, FEA checks)
  sim/twist_grip/    contact FEA (cam_fea.py, cam_fea_check.py), BO and LLM baselines, stored FEA runs
  sim/lubrication/   lubrication-regime model
  cad/               ring CAD and assembly check
  data/              containers.csv (the 11 caps and torques), datasets/cap_torques.py, study/ (all results)
related-work/        references.bib (the downloaded PDFs are kept out of the public repo)
```
