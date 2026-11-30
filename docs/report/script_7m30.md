# Learning to Doubt: 7:30 video storyboard

Times are video times. Speakers talk live; the video only shows the animation for each line.

## 0:00 · 1 · The system · Yongru Chen
*0:00–0:15: 15-second pause (self-introductions). The video holds still.*

- **0:15** · slide 1 · Our project is Learning to Doubt: a general classification agent driven by an LLM.
- **0:21** · slide 1 · Every dot behind this title is one real experiment the agent chose by itself, two hundred and thirty-nine in total.
- **0:29** · slide 1 · This is the story of how it chased noise, how we taught it to doubt, and what that taught us.
- **0:37** · slide 2 · The task is simple to state.
- **0:40** · slide 2 · Given a task configuration and data, the system must return a trained model and test predictions.
- **0:47** · slide 2 · No human steers it during a run, and the test set is used only once, after the model is chosen.
- **0:55** · slide 2 · The LLM may spend at most twenty RMB per task.
- **1:00** · slide 2 · The design covers tables, text and images; the planner was evaluated on the two released binary tasks.
- **1:07** · slide 3 · The system has three parts.
- **1:09** · slide 3 · The agent, DeepSeek-V4-Pro, proposes one experiment at a time and explains why, but never trains a model or touches files.
- **1:18** · slide 3 · The ML engine does the opposite: it profiles, trains, tunes and diagnoses, and never calls an LLM.
- **1:25** · slide 3 · Between them sits the runner, the only bridge: it runs the loop, enforces time and budget, logs every event and selects the final model.
- **1:34** · slide 3 · The test split is opened once, at the very end.
- **1:39** · slide 4 · Each iteration follows one loop: review, verify, decide, run and diagnose.
- **1:44** · slide 4 · Three checks guard it.
- **1:46** · slide 4 · Every quoted number must match the logs, generated feature code runs in a sandbox first, and the worst-case cost of each call is reserved before it is sent.
- **1:57** · slide 4 · Boyong will now show what happened when we let it run.
## 2:02 · 2 · Teaching it to doubt · Boyong Hou
*2:02–2:17: 15-second pause (handover). The video holds still.*

- **2:17** · slide 5 · Our first full version could run up to fifty experiments.
- **2:22** · slide 5 · On the headline task it used forty-one, and only the four-hour limit stopped it.
- **2:28** · slide 5 · Validation climbed to 0.796, but the test score was only 0.765.
- **2:33** · slide 6 · The logs told us why.
- **2:36** · slide 6 · First, chasing noise: nineteen seed re-runs, and not one beat the best by more than one standard error.
- **2:43** · slide 6 · Second, repeating a collapse: a model at chance level was tried again with a new seed, and failed again.
- **2:51** · slide 6 · Third, budget pressure: one run spent so much it could no longer afford its own closing decision.
- **2:58** · slide 7 · So we taught it to doubt, not by retraining the LLM, but by changing what it sees and what it may do.
- **3:07** · slide 7 · Every prompt now shows the validation noise, and quoted evidence is checked against the log.
- **3:13** · slide 7 · After three experiments without a gain it must switch category, and weak model families were removed.
- **3:20** · slide 7 · We tested each change cheaply, by replaying logged decisions for about half an RMB each.
- **3:27** · slide 8 · Here is the submitted coupon run.
- **3:30** · slide 8 · The agent combined the type of venue with how often the driver visits such venues.
- **3:36** · slide 8 · That one idea lifted validation from 0.748 to 0.763.
- **3:40** · slide 8 · After nine of twelve experiments it stopped by itself, saying nothing left could beat the noise.
- **3:47** · slide 9 · The headline run began badly, at the level of a coin flip.
- **3:52** · slide 9 · The agent read its most confident mistakes and noticed that the label compares two headlines, so swapping them should flip the label.
- **4:01** · slide 9 · Training with that swap, accuracy jumped to 0.767 in a single step.
- **4:07** · slide 10 · This is what we submitted: 0.7718 on coupon and 0.7522 on headlines.
- **4:12** · slide 10 · Each cost under nine RMB, with no human intervention and no seed re-runs.
- **4:18** · slide 10 · Guofu will now ask whether all this doubt actually paid off.
## 4:23 · 3 · What it taught us · Guofu Tang
*4:23–4:38: 15-second pause (handover). The video holds still.*

- **4:38** · slide 11 · Did doubt raise the score? Honestly, no.
- **4:41** · slide 11 · Our very first version is still about one point ahead on both tasks.
- **4:47** · slide 11 · But neither gap survives a correction for multiple comparisons, which led us to a harder question.
- **4:53** · slide 12 · Would a pipeline without any LLM do just as well?
- **4:58** · slide 12 · We ran the same pipeline with a fixed set of rules and with random search.
- **5:04** · slide 12 · On coupon, both match the agent: tuned tree models are hard to beat on tables.
- **5:11** · slide 12 · On headlines, the fixed recipe falls to 0.729, significantly below the agent, because it misses the pair structure.
- **5:18** · slide 12 · Random search found it only by luck.
- **5:22** · slide 13 · From version one on, none of fifty-seven version pairs differs after correction.
- **5:27** · slide 13 · And the submitted runs used less than half of the budget.
- **5:32** · slide 13 · With a strong model, an ample budget and a standard task, accuracy seems to sit on a plateau set by the data.
- **5:41** · slide 13 · Our design changed how we reached it, through cost, robustness and reading the task, more than where it lies.
- **5:49** · slide 13 · We say this with care: one run per version, two tasks, and harder settings may reward design more.
- **5:56** · slide 14 · So the agent we trust is one that shows its doubts.
- **6:01** · slide 14 · Every decision is on record, it costs under nine RMB a task, and it knows when to stop.
- **6:09** · slide 14 · Scan the code to explore it yourself. Thank you, and we welcome your questions.

## 6:15 · Closing screen with QR code (5 s)

## 6:20–7:30 · Q&A appendix: slides 1–14, 5 s each (use ←/→ to jump 5 s)
