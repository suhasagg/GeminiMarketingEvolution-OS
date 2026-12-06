# Evaluation and reproducibility

Run the dependency-free CLI on a fresh local database, and record the exact commit, Python version, seeds, policy IDs and reports. A pending candidate is not an automatically deployed policy.

    gme --db demo.db experiment --n 60
    gme --db demo.db history
    gme research --n 60 --generations 3 --workers 2
    python -m gme.causal
    python bench/run.py

The benchmark reports observed local search duration and holdout data; no precomputed numbers or live advertising results are included.

For a real authorized matched-pair experiment, exact CSV headers:
treated_pre,treated_post,control_pre,control_post,incremental_spend

    python -m gme.causal --csv pairs.csv --confirm-authorized-aggregates

Use independent geographic units, randomized assignment, fixed measurement window and correct incremental spend. Check pre-period comparability, interference, missingness, sample size and sensitivity. Use a prespecified analysis plan, multiple-testing correction and independent statistical review. Do not report synthetic iROAS as a measured Google Ads metric.

## Suggested comparison
Compare a fixed equal-spend baseline, exhaustive bounded search and optional Gemini proposal on the same independently held-out market draws. Report net value, iROAS, geographic regression fraction, interval width, sample sizes, model-call cost and runtime. Use independent real-world experiments to test external validity.
