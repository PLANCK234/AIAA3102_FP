# Example: Flowers102

**Task.** 102 flower species, official Oxford splits: 1,020 training images (10 per class), 1,020 validation,
6,149 test. Fine-grained and tiny per class.

**Run it.**

```bash
python examples/flowers102/prepare_data.py examples/flowers102/data   # downloads and arranges the images
python main.py run --task examples/flowers102/task.yaml --mode formal
```

**What the agent did** (DeepSeek-V4-Pro planner, [full log](run/events.jsonl), [report](run/report.md)):

| # | Experiment | Validation | Why the agent chose it |
| --- | --- | --- | --- |
| 1 | ResNet-18, 224 px | 0.9088 | Strong pretrained baseline to measure the noise against |
| 2 | ResNet-18, 320 px | 0.9343 | Images are about 667×500, so 224 px discards detail |
| 3 | ResNet-50, 320 px | 0.9441 | Resolution is at the catalogue maximum; try capacity |
| 4 | Average of 2 and 3 | **0.9520** | The two disagree on 7% of images, so averaging should help |
| 5 | ResNet-50, lower learning rate, 20 epochs | 0.9324 | Last plausible lever (overfitting); it did not help |

Then it stopped on its own: the catalogue was exhausted and no remaining ensemble beat the noise.

**Result.** Test accuracy **0.9351** (balanced 0.9487), 63 minutes on one 8 GB GPU, 6.24 RMB of LLM usage. Two
calls hit a network error and are booked at their worst-case cost, so the real cost is lower.
