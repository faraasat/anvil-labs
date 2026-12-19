# Emerald check (job 01a28dff, 2026-12-19, 4000 shots per circuit)
Mean-energy z-score vs uniform sampling (negative = lower energy than uniform, i.e. a signal), encoded circuit vs scrambled control:
| N | CZ | enc | ctl | uniform mean E | enc mean E | ctl mean E |
|---|---|---|---|---|---|---|
| 9 | 992 | -0.65 | +0.32 | 36.0 | 36.26 | 35.87 |
| 10 | 1498 | -1.31 | -2.01 | 45.0 | 45.61 | 45.94 |
| 12 | 2906 | -19.8 | -18.9 | 66.0 | 78.67 | 78.08 |
Reading: encoded and control circuits are indistinguishable and do not beat uniform sampling; at N=12 both are far above the uniform mean (hardware noise raises the energy, z sign reflects distance from uniform in the wrong direction). No signal at N=9-12, so the extended design was not run.
