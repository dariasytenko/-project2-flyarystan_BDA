
# FlyArystan Flight Delay Propagation Analysis

**Course:** Business Data Analytics  
**Project:** Project 2  
**Research Topic:** Analysis of Flight Delays and Delay Propagation at FlyArystan

## 1. Project Overview

This project investigates potential delay propagation across consecutive flights operated by the same aircraft at FlyArystan.

The analysis focuses on two factors:
- Aircraft turnaround time.
- Previous flight arrival delay.

Due to the lack of publicly available flight-level operational data, the project uses a simulated dataset calibrated with selected public company and industry information.

**Important:** All flight-level observations are simulated and do not represent actual FlyArystan operational records.

## 2. Research Question

Are aircraft turnaround time and the previous flight's arrival delay associated with the subsequent flight's departure delay?

## 3. Research Hypotheses

The study tests two hypotheses using two-sided Spearman rank correlation at a significance level of α = 0.05.

**H1 — Turnaround Time and Departure Delay**
- H0₁: There is no statistically significant correlation between aircraft turnaround time and subsequent departure delay.
- H1₁: There is a statistically significant correlation between aircraft turnaround time and subsequent departure delay.

**H2 — Previous Arrival Delay and Departure Delay**
- H0₂: There is no statistically significant correlation between previous flight arrival delay and subsequent departure delay.
- H1₂: There is a statistically significant correlation between previous flight arrival delay and subsequent departure delay.

Only subsequent flights (`leg_number > 1`) were included in hypothesis testing (n = 1,196).

## 4. Dataset Description

The simulated dataset contains:
- 1,500 flight observations.
- 20 variables.
- 304 first flights (`leg_number = 1`).
- 1,196 subsequent flights (`leg_number > 1`).

Structural missing values in `previous_arrival_delay`, `turnaround_time`, and `planned_turnaround` occur on first flights because no previous flight exists. These values were retained and not imputed.

## 5. Key Findings

| Hypothesis | Spearman ρ | p-value | Interpretation |
|---|---:|---:|---|
| H1: Turnaround time → Departure delay | 0.095 | 0.001 | Very weak positive association |
| H2: Previous arrival delay → Departure delay | 0.613 | < 0.001 | Strong positive association |

Both null hypotheses were rejected at α = 0.05.

The association between previous arrival delay and subsequent departure delay was substantially stronger than the association between turnaround time and subsequent departure delay.

These findings describe the simulated dataset only. Correlation does not establish causation.

## 6. Limitations

The dataset uses simulated flight records, illustrative routes, block times, aircraft identifiers, schedules, weather conditions, and rotation patterns.

The simulated external-delay indicators differ from the company's publicly reported estimates. This difference is documented rather than artificially adjusted.

The results must not be interpreted as empirical evidence of FlyArystan's actual operational performance or used to make real operational decisions.

## 7. Repository Contents

| File | Description |
|---|---|
| `flyarystan_simulated_flights.csv` | Original simulated dataset |
| `flyarystan_data_clean.csv` | Cleaned dataset |
| `analysis.ipynb` | Data cleaning, EDA, hypothesis testing and robustness checks |
| `flyarystan_simulation.py` | Dataset generation script |
| `Data note BDA_9.pdf` | Data sources, structure and limitations |
| `Final Memo BDA_8.pdf` | One-page project summary |

## 8. Reproducibility

The dataset was generated using Python with a fixed random seed (2026).

Install the required libraries:

```bash
pip install pandas numpy scipy matplotlib jupyter
```

Run the generator:

```bash
python flyarystan_simulation.py
```

Open `analysis.ipynb` from the repository root and run all cells sequentially.

## 9. Data Sources

Public information from FlyArystan and aviation industry research was used to ground selected simulation assumptions.

Full source references and methodological details are provided in the accompanying Data Note.

---

**Academic Project — Business Data Analytics**
