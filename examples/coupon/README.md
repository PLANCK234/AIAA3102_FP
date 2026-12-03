# Example: coupon acceptance (tabular)

**Task.** Will a driver accept a coupon offered while driving? 21 categorical features about the coupon, the driver
and the trip; 8,117 / 2,030 / 2,537 rows for train / validation / test. See [data/README.md](data/README.md).

```bash
python main.py run --task examples/coupon/task.yaml --mode formal
```

**What the agent did** ([full log](run/events.jsonl), [report](run/report.md)). It started with tuned histogram
gradient boosting (0.7498), then wrote feature code that combines the type of venue a coupon is for with how often
the driver visits such venues; with tuning this reached 0.7631. Random forest and extra trees did not beat it.
After 9 of its 12 allowed experiments it stopped by itself, judging that nothing left could beat the noise.

**Result.** Test accuracy **0.7718** (validation 0.7650), 86 minutes, 8.98 RMB. The delivered model is in
[run/final_model.joblib](run/final_model.joblib):

```bash
python main.py predict --model examples/coupon/run/final_model.joblib --data examples/coupon/data/C_test.npy --output pred.csv
```

This is an easy task: tuned tree ensembles are hard to beat on small tables, and a rule-based run without any LLM
reaches similar accuracy. It is here as a reliability check.
