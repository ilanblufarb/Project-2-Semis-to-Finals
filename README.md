# Semis to Finals: Modeling Performance Carryover in Competitive Bouldering

**Author:** Ilan Blufarb  
**Context:** Independent Data Science & Statistical Modeling Project  

## Overview
Inspired by a May 2026 *Inside Climbing* feature suggesting that *"winning the semi-final can be a curse"* due to the reset scoreboard in finals, this project empirically tests whether semi-final performance predicts final-round outcomes in elite competitive bouldering or whether finals act as a true blank slate.

Analyzing finalists across the combined **2025 and 2026 World Climbing Series** seasons, the pipeline separates true within-athlete performance carryover from individual baseline ability and round-to-round boulder difficulty.

---

## Methodology & Code Architecture
The workflow spans data acquisition in Python and statistical modeling in R:

1. **Automated Data Scraping (`data collection (2025-2026).py`):** Queries the official IFSC Results API (`ifsc.results.info`) across 12 World Climbing Series events (2025–2026), extracting round-by-round athlete rankings, total scores, and boulder-level zone/top attempts into `World_Climbing_2025_2026_dataset.csv`.
2. **Data Cleaning & Longitudinal Pairing (`semis to finals LMM.Rmd`):** Filters out qualification rounds and pairs each finalist's semi-final and final total scores within unique competition-event-gender brackets (`Comp_Event`).
3. **Linear Mixed-Effects Modeling (`lme4` / `lmerTest`):** Fits a maximum-likelihood mixed-effects model (`Final_Score ~ Semi_Score + Comp_Event + (1 | Athlete)`) controlling for round difficulty as fixed effects and athlete baseline skill as a random intercept, accompanied by residual and normal Q-Q diagnostics.
4. **Non-Parametric Validation & Within-Athlete Decomposition:** Runs a 5,000-iteration within-round permutation test (randomly shuffling semi-final scores among finalists inside each event) to verify statistical significance, and plots within-athlete deviations from personal baselines to highlight notable comeback outliers.

---

## Repository Contents
* `data collection (2025-2026).py` – Python scraper collecting official IFSC bouldering competition results.
* `World_Climbing_2025_2026_dataset.csv` – Processed dataset covering the 2025–2026 World Climbing Series events.
* `semis to finals LMM.Rmd` – R Markdown script containing data preprocessing, linear mixed-effects modeling, 5,000-iteration permutation testing, and diagnostic/outcome visualizations.

---

## Installation & Usage

### R Analysis (`semis to finals LMM.Rmd`)
* **Prerequisites:** R (4.2+) with `lme4`, `lmerTest`, and `rmarkdown` installed.
* Place `World_Climbing_2025_2026_dataset.csv` in the same directory as `semis to finals LMM.Rmd` and knit the document (or run chunks interactively in RStudio).

### Python Scraper (`data collection (2025-2026).py`)
* **Prerequisites:** Python 3.9+ with `requests` and `pandas`.
```bash
pip install requests pandas
python "data collection (2025-2026).py"
