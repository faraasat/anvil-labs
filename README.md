# ANVIL: when do quantum, machine-learned and annealed seeds pay?

Code, registrations, run tables and supplement for the article "ANVIL: when do quantum, machine-learned and annealed seeds pay? Seed cost and restarted baselines for low-autocorrelation binary sequences" by Farasat Ali.

A published quantum-seeded memetic tabu search on the low-autocorrelation binary sequence (LABS) problem was compared with a random start, and the cost of the seed was left out. This study charges that cost and uses stronger classical baselines: pools of annealed sequences, a random start that is restarted every 10^7 evaluations, and a self-avoiding walk. It also puts trained generative models (a transformer and a matrix-product-state Born machine) and an exactly simulated quantum circuit on the same cost scale.

Archived copy: https://doi.org/10.5281/zenodo.25534281 (version 1.7.1). That version predates the studies in `experiments/p87t/` and `experiments/p87u/`.

## Where things are

| Path | Contents |
|---|---|
| `docs/phases/` | The protocol of each study. Results and departures were added to the same file later; the history shows both states |
| `scripts/p87/` | First study (N = 27 to 37): the search `mts.py`, seed generators `seeds.py`, random streams `nb.py`, tests `test_labs.py` |
| `experiments/p87b/` | Runs on a superconducting processor, noise model, weakened search |
| `experiments/p87d/` to `p87i/` | Annealing ceiling, seeded search at N = 40 to 50, matched controls, learned seed, robustness checks |
| `experiments/p87j/` | Cost criterion, blind test, self-avoiding walk, program-search seeder, maximum cut and spin glass |
| `experiments/p87n/`, `p87o/` | Noiseless circuit simulation, energy-matched control, ten-instance replication |
| `experiments/p87r/` | The restarted random start |
| `experiments/p87t/` | Restart test at three lengths not used to choose the cutoff, growth base, population spread, accepted moves |
| `experiments/p87u/` | Trained generative models as seeds, time per sample, program-search seeder against the restarted start |
| `data/` | Per-run tables. `tts` counts evaluations to the optimum; `status` is 1 if it was reached and 2 if the run hit the cap |
| `results/` | Summaries behind the tables, and the archives of the later cloud runs (`results/p87/runs/`). `results/p87t/` and `results/p87u/` hold every run of the last two studies |
| `papers/P87-labs-seed-control/submission/` | Online Resources 1 to 3 |
| `papers/P87-labs-seed-control/figures/` | Figures |

P87 is the internal number of this study, and the letters are its parts.

## Running it

```
pip install -r requirements.txt
python scripts/p87/test_labs.py
sh reproduce.sh
```

`reproduce.sh` needs only NumPy. It rewrites the revision analyses, the two restart tests and the learned-seed scores into `out/`, to compare with `results/p87o/`, `p87r/`, `p87t/` and `p87u/` (the last digits of a float may differ between machines). The searches themselves take hours of CPU time; each protocol gives its command and cost.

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

- The weights of the trained models are not included. `experiments/p87u/gen_seed.py` trains them again with the registered seeds in about 4 GPU hours; GPU arithmetic can change the last digits.

## Licence

Code: MIT (`LICENSE`). Text, data and figures: CC BY 4.0 (`LICENSE-DATA.md`).
