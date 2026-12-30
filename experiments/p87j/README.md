# P87j Colab runner (CPU, free)
File: `p87_runner.py` (self-contained; numpy and numba are preinstalled on Colab). Upload it (Files panel, or `from google.colab import files; files.upload()`), then run ONE case per cell. Each call appends one row to `rows.csv` and prints it; copy `rows.csv` out after every cell (Colab drops runtimes).

```
!python p87_runner.py bar --N 40 --rep 0 --out rows.csv        # one bar-curve case: 1e5 annealing samples
!cat rows.csv | tail -1
!python p87_runner.py mts --N 40 --arm SADIV --run 0 --master 20270002 --out rows.csv   # one MTS run, arms R, SA40N, SADIV
```
Loop-free by design; a for-loop over reps is fine inside one cell if each iteration calls the CLI (rows are flushed at once).

Expected core-time (from the P87i ceiling run, 8 lengths x 30 reps = 1.2 core-h on a laptop core): a bar case is about 1 s at N=22, 10 s at N=36, 20 to 40 s at N=44 to 50.
- Bar curve: 23 lengths x 30 reps, about 0.7 core-h (cap 8).
- MTS runs (held-out): the 100-run P87g study took 10.3 core-h for 600 runs at N=40/42/44 (about 60 s per run; the annealing-pool arm adds about 25 s per run for its seed). 4 arms x 3 lengths x 100 runs is about 15 core-h; Colab free CPU has 2 cores, so plan about 8 wall-hours. For the random-start, SA40N and pool arms, reuse the stored P87g runs where the master seed is not required to differ (arms must share the cap and counting; see registration).
