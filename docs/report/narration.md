# Learning to Doubt: speaker script

15 slides, about 6 minutes at 135 words per minute, plus pauses. The same text is in the slide notes.

## 1. Learning to Doubt

*about 0:22*

Every dot behind this title is a real experiment. Our agent ran two hundred and thirty-nine of them, and nobody chose a single one by hand during a run. This is the story of how it chased noise, how we read its logs, and how it learned when to stop.

## 2. Classify this. Then we leave the room.

*about 0:22*

The task sounds simple. Hand an agent a folder of data and one line: classify this. Then leave the room. It must work for tables, text and images. Nobody may steer it. The test set opens once. And it may spend at most twenty RMB on language model calls.

## 3. One thinks, one works, one keeps them apart

*about 0:22*

So we split the system in three. The agent thinks, but never trains a model or touches a file. The engine trains, but never calls a language model. The runner sits between them, passes one experiment at a time, and is the only part that can unlock the test set.

## 4. Every decision has to survive a check

*about 0:20*

Before each experiment the agent writes a review and proposes up to three ideas. Then we check it. Are the numbers it quotes real? Does the code it wrote run safely? Only then does it choose one experiment, and the results feed the next review.

## 5. Our first agent could not stop

*about 0:24*

Our first full version was allowed fifty experiments. On the headline task it used forty-one, and only the four-hour limit stopped it. Look at the hollow dots. Fourteen experiments used a changed random seed. Its validation score climbed to zero point seven nine six. On the test set it was zero point seven six five.

## 6. The logs told us why

*about 0:24*

Accuracy alone could not explain this, but the logs could. Nineteen times it re-ran a finished model with a new seed. None beat the best by more than one standard error. Once it collapsed to chance, and repeated the same settings. And one run hit the budget limit before it could finish its plan.

## 7. So we taught it to doubt

*about 0:22*

We did not train the language model. We changed what it sees and what it must justify. It now sees how noisy its scores are. Its claims are verified. Three tries of one kind without a gain mean it must try another. And weak model families left the menu.

## 8. A half-RMB exam for every new prompt

*about 0:29*

A full run takes an hour or more, so we built a cheaper exam. We rebuild a past decision from the logs and ask the new prompts the same question. Of nine recorded mistakes, six were fixed. Two new answers had no effect, and one is a judgement call. We changed our checker along the way, so we do not call this a clean sweep.

## 9. Coupon: one good idea, then a full stop

*about 0:24*

Here is the submitted coupon run. The agent combined two facts: what kind of venue the coupon is for, and how often the driver visits such venues. That lifted validation from zero point seven four eight to zero point seven six three. After nine experiments it stopped by itself, with three still unused.

## 10. Headlines: it failed, read its mistakes, and recovered

*about 0:23*

The headline run begins with a failure, at the level of a coin flip. The agent read its most confident mistakes and concluded that swapping the two headlines should flip the label. The next experiment, which also used a larger model, reached zero point seven six seven. Later ideas added little.

## 11. What we submitted

*about 0:19*

These are the submitted results. Zero point seven seven one eight on coupon, and zero point seven five two two on headlines. Each task cost under nine RMB. There were no seed re-runs and no calls with unknown usage in either run.

## 12. Did doubt raise the score? No.

*about 0:27*

Did all this doubt raise the score? No. Our first version still scored about one point higher on both tasks. Paired tests give p values of zero point zero seven and zero point zero three six, before any correction. Version one delivered ensembles, which our rules now discourage. Some of what we called noise may have been a small real gain.

## 13. The same pipeline, beyond the two tasks

*about 0:21*

The unseen task could be anything, so we ran the same pipeline on three public datasets: a table with seven classes, a single text column, and images. All three ran from start to finish. This used our rule-based planner, so it tests the pipeline, not the agent's judgement.

## 14. What we would not claim

*about 0:20*

A talk about doubt should doubt itself. We saw test scores between versions, so ours are slightly optimistic. We have one run per version. Our lessons come from these same two tasks. And prompt rules are requests: the agent broke one in the submitted run.

## 15. Trust an agent that shows its doubts

*about 0:20*

We set out to build an agent that scores well. What we value most is an agent whose every decision can be read, checked and questioned. It is cheaper, it knows when to stop, and it leaves a trail. Thank you. We welcome your questions.
