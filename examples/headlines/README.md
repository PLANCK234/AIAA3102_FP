# Example: headline click-through (text pairs)

**Task.** Two headlines were A/B-tested for the same story; which one had the higher click-through rate?
8,301 / 940 / 3,232 pairs for train / validation / test. See [data/README.md](data/README.md).

```bash
python main.py run --task examples/headlines/task.yaml --mode formal
```

**What the agent did** ([full log](run/events.jsonl), [report](run/report.md)). Its first fine-tune (DistilRoBERTa)
scored 0.5223, a coin flip. Reading its most confident mistakes, the agent noted that the label compares two
headlines, so swapping them must flip the label; the next experiment, RoBERTa-base with this pair-swap augmentation,
reached 0.767. It then added text features through feature code; the best model (experiment 7) reached 0.7766. All 12
allowed experiments were used.

**Result.** Test accuracy **0.7522** (validation 0.7766), 136 minutes, 8.56 RMB. The fine-tuned model (about 420 MB)
is not stored in the repository.
