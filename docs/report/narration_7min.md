# Learning to Doubt (7-minute version, three speakers)

Total 862 words. At a presenting pace of about 140 words per minute this is about 6.6 minutes including slide changes.

| Speaker | Slides | Time |
|---|---|---|
| Yongru Chen | 1–4 | about 2.1 min |
| Boyong Hou | 5–10 | about 2.5 min |
| Guofu Tang | 11–14 | about 1.9 min |

## Yongru Chen

**Slide 1 · Learning to Doubt** (64 words, ~29 s)

Good afternoon. We are Yongru Chen, Boyong Hou and Guofu Tang. Our project is Learning to Doubt: a general classification agent driven by an LLM. Every dot behind this title is one real experiment that the agent chose by itself, two hundred and thirty-nine in total. Our story is how it chased noise, how we taught it to doubt, and what that taught us.

**Slide 2 · Classify this. Then we leave the room.** (70 words, ~32 s)

The task is simple to state. The system receives a task configuration and data, and must return a trained model and test predictions. No human steers it during a run. The test set is used once, after the model is chosen. And the LLM may spend at most twenty RMB per task. The design covers tables, text and images; the LLM planner was evaluated on the two released binary tasks.

**Slide 3 · Agent, runner and ML engine** (79 words, ~36 s)

The system has three parts. The agent, DeepSeek-V4-Pro, proposes one experiment at a time and explains why. It never trains a model and never touches files. The ML engine does the opposite: it profiles the data, trains, tunes and diagnoses, and never calls an LLM. Between them sits the runner, the only bridge. It runs the loop, enforces time and budget, logs every event and selects the final model. The test split is opened once, at the very end.

**Slide 4 · Every decision has to survive a check** (69 words, ~32 s)

Each iteration follows the same loop: review the evidence, verify it, decide on one experiment, run it, and diagnose the result. Three checks guard it. Every number the agent quotes must match the logs. Feature code it writes runs in a sandbox first. And the worst-case cost of each LLM call is reserved before the call is sent. Boyong will now show what happened when we let it run.

## Boyong Hou

**Slide 5 · Our first agent could not stop** (44 words, ~21 s)

Thank you. Our first full version could run up to fifty experiments. On the headline task it used forty-one, and only the four-hour limit stopped it. Validation climbed to 0.796, but on the test set it reached 0.765. Much of that climb was noise.

**Slide 6 · The logs told us why** (72 words, ~33 s)

The logs told us why. First, chasing noise: nineteen times it re-ran a model with a new random seed, and not once did that beat the best result by more than one standard error. Second, repeating a collapse: a model that scored at chance was tried again with a new seed, and failed again. Third, budget pressure: one run spent so much that it could no longer afford its own closing decision.

**Slide 7 · So we taught it to doubt** (70 words, ~32 s)

So we taught it to doubt. We did not retrain the LLM; we changed what it sees and what it may do. Every prompt now shows the validation noise. Quoted evidence is checked against the log. After three experiments without a gain, it must switch category. And we removed weak model families from the catalogue. We tested each change cheaply, by replaying logged decisions for about half an RMB each.

**Slide 8 · Coupon: one good idea, then a full stop** (54 words, ~25 s)

Here is the submitted coupon run. The agent combined two facts: the type of venue a coupon is for, and how often the driver visits such venues. That one idea lifted validation from 0.748 to 0.763. After nine of its twelve experiments, it stopped by itself, saying that nothing left could beat the noise.

**Slide 9 · Headlines: it failed, read its mistakes, and recovered** (51 words, ~24 s)

The headline run began badly: a fine-tuned model at the level of a coin flip. The agent read its most confident mistakes and noticed that the label compares two headlines, so swapping them should flip the label. It trained with that augmentation, and accuracy jumped to 0.767 in a single step.

**Slide 10 · What we submitted** (38 words, ~18 s)

So this is what we submitted: 0.7718 on coupon and 0.7522 on headlines, each for less than nine RMB, with no human intervention and no seed re-runs. Guofu will now ask whether all this doubt actually paid off.

## Guofu Tang

**Slide 11 · Did doubt raise the score? No.** (38 words, ~18 s)

Thank you. Did doubt raise the score? Honestly, no. Our very first version is still about one point ahead on both tasks, although neither gap survives a correction for multiple comparisons. That led us to a harder question.

**Slide 12 · Would a pipeline without an LLM do as well?** (75 words, ~34 s)

Would a pipeline without any LLM do just as well? We ran the same pipeline with two planners that never call an LLM: a fixed set of rules, and random search. On coupon, both match the agent; tuned tree models are simply hard to beat on tables. On headlines, the fixed recipe falls to 0.729, significantly below the agent, because it misses the pair structure the agent discovered. Random search found it only by luck.

**Slide 13 · Reflection: design changed how, not where** (94 words, ~42 s)

This is our reflection. From version one onwards, none of fifty-seven pairs of versions differs after correction, and the submitted runs used less than half of the budget. With a strong model, an ample budget and a standard task, accuracy seems to sit on a plateau set by the data. Our design changed how we reached it, through cost, robustness and reading the structure of the task, more than where it lies. We say this with care: we have one run per version and two tasks, and harder settings may well reward design more.

**Slide 14 · Trust an agent that shows its doubts** (44 words, ~21 s)

So the agent we trust is one that shows its doubts: every decision is on record, it costs under nine RMB per task, and it knows when to stop. Scan the code to explore the system yourself. Thank you, and we welcome your questions.
