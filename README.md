# ANVIL: when do quantum, machine-learned and annealed seeds pay?

Code, registrations, run tables and supplement for the article "ANVIL: when do quantum, machine-learned and annealed seeds pay? Seed cost and restarted baselines for low-autocorrelation binary sequences" by Farasat Ali.

A published quantum-seeded memetic tabu search on the low-autocorrelation binary sequence (LABS) problem was compared with a random start, and the cost of the seed was left out. This study charges that cost and uses stronger classical baselines: pools of annealed sequences, a random start that is restarted every 10^7 evaluations, and a self-avoiding walk. It also puts trained generative models (a transformer and a matrix-product-state Born machine) and an exactly simulated quantum circuit on the same cost scale. A pilot on random spin glasses and satisfiability instances tests a learned stopping rule and the head start that pools without the target give.

Archived copy: https://doi.org/10.5281/zenodo.25811068 (version 1.10.0).

## Where things are

| Path | Contents |
|---|---|
| `docs/phases/` | The protocol of each study. Results and departures were added to the same file later; the history shows both states |
| `scripts/p87/` | First study (N = 27 to 37): the search `mts.py`, seed generators `seeds.py`, random streams `nb.py`, tests `test_labs.py` |
| `experiments/p87b/` | Runs on a superconducting processor, noise model, weakened search |
| `experiments/p87d/` to `p87i/` | Annealing ceiling, seeded search at N = 40 to 50, matched controls, learned seed, robustness checks |
| `experiments/p87j/` | Cost criterion, blind test (with the registered N = 43 rerun to 3e10, `lc43.py`, `score_lc43.py`), self-avoiding walk, program-search seeder, maximum cut and spin glass |
| `experiments/p87n/`, `p87o/` | Noiseless circuit simulation, energy-matched control, ten-instance replication |
| `experiments/p87r/` | The restarted random start |
| `experiments/p87t/` | Restart test at three lengths not used to choose the cutoff, growth base, population spread, accepted moves |
| `experiments/p87u/` | Trained generative models as seeds, time per sample, program-search seeder against the restarted start |
| `experiments/p87v/` | Repeated circuit-seeded runs, second circuit simulator (`qsym.py`) for N = 33 to 35, registered price per shot, equal-energy test at N = 33 to 35 (`eqrun.sh`), random-instance pilot and learned stopping rule, registered memory test (`memory.py`, `mem_fit.py`; post hoc `mem_posthoc.py`) |
| `data/` | Per-run tables. `tts` counts evaluations to the optimum; `status` is 1 if it was reached and 2 if the run hit the cap |
| `results/` | Summaries behind the tables, and the archives of the later cloud runs (`results/p87/runs/`). `results/p87t/`, `results/p87u/` and `results/p87v/` hold every run of the last three studies; `results/p87n/SUPERSEDED.md` says which earlier ratios the repeated runs replace |
| `papers/P87-labs-seed-control/submission/` | Online Resources 1 to 3 |
| `papers/P87-labs-seed-control/figures/` | Figures |

P87 is the internal number of this study, and the letters are its parts.

## Running it

```
pip install -r requirements.txt
python scripts/p87/test_labs.py
sh reproduce.sh
```

`reproduce.sh` needs only NumPy. It rewrites the revision analyses, the two restart tests and the learned-seed scores into `out/`, to compare with `results/p87o/`, `p87r/`, `p87t/`, `p87u/`, `results/p87v/equiv.json` and `results/p87j/lc43_score.json` and `results/p87v/equiv_33_35.json` (the last digits of a float may differ between machines). The searches themselves take hours of CPU time; each protocol gives its command and cost.

The PDF of the supplement and the run archives are stored with Git LFS, so run `git lfs pull` after cloning.

## History

The study was carried out in a private repository that also holds other work. This repository contains the ANVIL files of that history, with the original commit dates. Copying a history changes the commit identifiers. The supplement cites two of the original ones, and `commit-map.tsv` lists every pair:

| Cited in the supplement | Here |
|---|---|
| `3d94bdd` | `c075c47` |
| `ebcaa0c` | `3bf6ff0` |

Trailer lines were removed from the commit messages; nothing else in them changed. Drafts of the article are not included.

## Not included

- Raw per-run arrays of the first study (N = 27 to 37) were not kept, so its intervals cannot be recomputed.
- Large raw files are listed with their hashes in `results/p87/MANIFEST.tsv`. The samples of the noiseless simulation can be regenerated with `experiments/p87n/qsim.py`.
- Some scoring scripts read the raw files from a local folder (`~/research-store/p87`). The same rows are in `data/`.
- `experiments/p87j/f_search.py` calls a hosted model through a small client that is not part of this repository. The programs it produced are in `results/p87/runs/p87j.tar.gz`.
- The device scripts need an IQM Resonance account and read the access token from the user's own file.
- The per-instance logs of the memory test (one `.npz` file per instance, under 1 MB in all) are in the Zenodo record as `p87v-mem-logs.tar.gz`; their summary is `results/p87v/runs/mem_memory.jsonl`.
- The search logs of the random-instance pilot and the price curve (one `.npz` file per instance) and the circuit samples at N = 27 to 35, about 150 MB in all, are not in this repository. They are in the Zenodo record as `p87v-raw-logs.tar.gz`; `experiments/p87v/price_fit.py` and `pilot_fit.py` read them.
- The weights of the trained models are not included. `experiments/p87u/gen_seed.py` trains them again with the registered seeds in about 4 GPU hours; GPU arithmetic can change the last digits.

## Licence

Code: MIT (`LICENSE`). Text, data and figures: CC BY 4.0 (`LICENSE-DATA.md`).
