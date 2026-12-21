# P87o: revision analyses (post hoc, 2026-12-21)
Not registered. Run on existing data after a review of the draft; no new experiments.
Scripts: experiments/p87o/ (km.py shared). Outputs: results/p87o/*.json. Data: zenodo/data/*.csv.
Run (from experiments/p87o, DATA = zenodo data folder, RES = results folder):
- python analysis_runs.py DATA ../../results/p87o/runs.json   (pool, walk, random start; ratios, quantiles, fixed-budget success)
- python analysis_nonopt.py DATA ../../results/p87o/nonopt.json (pools without an optimum; mixture check)
- python analysis_theory.py DATA RES ../../results/p87o/theory.json (exact sample count, c*, Clopper-Pearson, best pool size, pooled quantum ratio)
- python analysis_forecast.py DATA ../../results/p87o/forecast.json (odd-length forecasts against simple alternatives)
Paper: Section 2.3 (exact form, converse under assumptions A and B) and Section 3.12.
