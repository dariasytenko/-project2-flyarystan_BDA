# FlyArystan Flight Delay Propagation Analysis

## Project overview
This academic project explores potential delay propagation across consecutive flights operated by the same aircraft. Because verified flight-level operational data were not publicly available, the analysis uses a **simulated dataset** calibrated with selected public reference points. The observations do not represent actual FlyArystan flights.

## Research question
Are aircraft turnaround time and the previous flight's arrival delay associated with the subsequent flight's departure delay?

## Hypotheses
The statistical tests use only subsequent flights (`leg_number > 1`; n = 1,196).

- **H1:** Turnaround time is associated with subsequent departure delay.
  - H0₁: Spearman ρ = 0.
  - H1₁: Spearman ρ ≠ 0.
- **H2:** Previous flight arrival delay is associated with subsequent departure delay.
  - H0₂: Spearman ρ = 0.
  - H1₂: Spearman ρ ≠ 0.

Two-sided Spearman rank correlations are used with α = 0.05. Bootstrap confidence intervals use 5,000 resamples in the reported analysis. Correlation does not establish causation.

## Dataset
- 1,500 simulated flight records and 20 columns.
- 304 first flights (`leg_number = 1`) and 1,196 subsequent flights (`leg_number > 1`).
- Three structural missing-value fields on first flights: `previous_arrival_delay`, `turnaround_time`, and `planned_turnaround`. These are retained and not imputed.
- Dates are parsed as datetime in the analysis notebook.
- `departure_status` uses a 15-minute threshold as implemented in the generator.

## Key results
- H1: Spearman ρ = 0.095, p ≈ 0.001 — statistically significant but very weak positive association.
- H2: Spearman ρ = 0.613, p = 1.56 × 10⁻¹²⁴ — strong positive association in the simulated sample.
- These are findings from the simulation only, not empirical estimates of FlyArystan's real operations.

## External-delay metric clarification
The generator reports 51% as the share of **delayed flights** (`departure_status = "Delayed"`) with `external_delay = 1`. Across all 1,500 flights, 179 records (11.9%) have that flag. Separately, `external_delay_min` totals 4,653 minutes, approximately 37.0% of the 12,580 total departure-delay minutes. These are different denominators and must not be conflated with the company's publicly reported estimate of approximately 68–70% of delays attributed to external factors.

## Limitations
- Flight-level observations, aircraft identifiers, schedules, weather conditions, and rotations are simulated.
- Routes and block times are illustrative, not FlyArystan's actual timetable.
- Public benchmarks may use different definitions, periods, and denominators.
- No causal claim or operational recommendation about actual airline performance can be made from this dataset.
- The external-delay share in the simulation differs from the company's reported estimate; the generator was not adjusted after analysis to force a match.

## Reproduction
1. Install dependencies: `pandas`, `numpy`, `scipy`, `matplotlib`, `seaborn`, `nbformat`, `jupyter`.
2. Run `python flyarystan_simulation.py` to regenerate the simulated CSV (seed = 2026).
3. Open `notebooks/analysis.ipynb` and run all cells from top to bottom.

The generator was rerun during project assembly: it reproduced the uploaded CSV exactly and reported zero rotation-logic errors.

## Repository structure
```text
data/
  flyarystan_simulated_flights.csv
  flyarystan_data_clean.csv
notebooks/
  analysis.ipynb
visualizations/
  01_departure_delay_distribution.png
  02_on_time_performance.png
  03_internal_vs_external_causes.png
  04_departure_delays_by_season.png
  05_departure_delays_by_airport.png
  06_previous_arrival_vs_subsequent_departure.png
flyarystan_simulation.py
Data_Note.pdf
Final_Memo.pdf
README.md
```
