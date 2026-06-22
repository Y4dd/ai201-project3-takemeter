# TakeMeter

A fine-tuned classifier that detects the **rhetorical mode** of a post on r/cscareerquestions
(and adjacent tech-career subreddits) — not what it's *about*, but what the poster is *doing*
with it: venting, asking for advice, or arguing/recounting an experience.

## Community

**r/cscareerquestions** (and adjacent tech-career subreddits) — a high-volume forum where
software engineers and CS students post about layoffs, the AI-driven job market, offers and
career pivots, workplace culture, and burnout. The discourse mixes very different *kinds* of
posts on the same topics: someone venting about a layoff, someone asking for help deciding
between two offers, and someone arguing about where the industry is headed all show up in the
same thread. That variety in rhetorical mode — not topic — is what the community itself
implicitly sorts by when deciding how to respond (advice vs. solidarity vs. debate), and what
makes the posts classifiable along this axis. A topic taxonomy was tried first and scored
suspiciously high with a fine-tune barely beating the zero-shot baseline; rhetorical mode is
harder and more meaningful.

## Label taxonomy

| Label | Definition |
|---|---|
| `venting` | Primarily expresses emotion or seeks solidarity, with no genuine concrete question and no informational content. Also the residual bucket for posts that are emotionally flat but fail both other rules (no real story/data/event, no defended thesis, no primary-point ask) — e.g. a bare market-trivia question with no personal stakes. |
| `advice_seeking` | Poses a genuine, concrete, actionable question or decision and wants input from the reader — and that ask must be the post's *primary point*, not a tag-on. |
| `commentary` | Either asserts and defends an opinion about the field/market/AI, **or** recounts a specific personal experience, story, data, or news event — without a concrete ask. |

**Precedence rule** (resolves posts that mix modes, applied top-down): genuine primary-point
question → `advice_seeking`; else defended position or recounted story/data/event →
`commentary`; else → `venting`. Rhetorical questions ("anyone else?", "why is this happening to
me?") never count as a genuine ask on their own.

This started as a four-label design (`commentary` split into `industry_take` and
`experience_sharing`), merged into three after the two were each far under the 20% balance
target on real annotated data — see `planning.md` for the full design history.

### Examples

**`venting`**
- _"Getting rejected at final stage just breaks me. Going through months and multiple rounds
  just to get rejected in final round sucks."_ — emotion, no ask.
- _"Why are companies so evil now? Everyone used to be so nice… Everyone's just scared running
  for their jobs now."_ — rhetorical groan, no genuine question.

**`advice_seeking`**
- _"Fidelity vs Lockheed (New Grad)… Which would be better for overall career growth especially
  as a first job?"_ — concrete decision.
- _"First offer after being laid off for 6 months but the pay isn't quite there… should I just
  take this job in the meantime for the stability?"_ — actionable question.

**`commentary`**
- _"Anyone else just tired of the AI gaslighting? … It's a pattern recognition engine and
  nothing more… LLMs will always be limited by the data it's trained on."_ — defended position.
- _"Robinhood Lays off 10% of staff. [link]"_ — shares an event, no ask, no thesis.

## Data collection

- **Source:** 197 public posts (titles + self-text) collected from the community above. Public
  content only.
- **Labeling process:** posts were LLM pre-labeled against the rhetorical-mode definitions
  above, then human-reviewed; every boundary case was flagged in a `notes` field and escalated
  rather than skim-labeled. A second council-style review pass re-examined 49 flagged
  `needs_review` posts and tightened the `advice_seeking` standard (the ask must be the post's
  primary point, not just genuine) — see `planning.md` for the full reasoning log.
- **Label distribution (final, 197 examples):** `advice_seeking` 61.9%, `venting` 20.8%,
  `commentary` 17.3%.

### Three difficult examples and how they were decided

1. **Revoked-offer post** — a story about a rescinded offer after a drug test, ending with a
   tag-on "how did you handle it?" → decided `commentary`, not `advice_seeking`, because the
   story dominates the post and the closing question isn't the post's primary point (the
   tightened rule 1 standard).
2. **AI-devaluation reflection** ending "should I just make another one" → decided `venting`,
   because the post's actual point is processing the feeling of being replaced by AI; the
   "should I" is a soft rhetorical aside, not a real open decision.
3. **Internship return-offer story**, closing question asking about *others'* outcomes (not a
   pending decision of the poster's own) → reclassified from `advice_seeking` to `commentary`
   during the council pass, since it recounts a specific personal experience without a real ask.

## Fine-tuning

- **Base model:** `distilbert-base-uncased`, fine-tuned with a 3-class classification head.
- **Split:** 70/15/15 train/val/test, stratified by label (138/30/30 examples).
- **Training setup:** 12 epochs, batch size 16, learning rate 2e-5, weight decay 0.01,
  `warmup_ratio=0.1`, best checkpoint selected by validation macro-F1.

### Hyperparameter decisions (and a bug fix)

The starter notebook's defaults (`warmup_steps=50`, `num_train_epochs=3`,
`metric_for_best_model="accuracy"`) caused the first fine-tuning run to collapse completely
onto the majority class (`advice_seeking` predicted for 100% of the test set). Two issues:

1. **`warmup_steps=50` exceeded total training steps.** With ~138 training examples and batch
   size 16, 3 epochs produces only ~27 optimizer steps — fewer than the warmup period, so the
   learning-rate schedule never finished ramping up and the model trained at a near-zero
   effective LR the entire run.
2. **`metric_for_best_model="accuracy"`** rewards a checkpoint that ignores minority classes
   entirely on this 62/21/17-imbalanced dataset, actively selecting for collapse.

Fixed by switching to `warmup_ratio=0.1` (scales with actual step count), adding macro-F1 to
`compute_metrics` and using it for checkpoint selection, and adding **class-weighted
cross-entropy loss** (weights inversely proportional to class frequency) so the optimizer can't
minimize loss by ignoring `venting`/`commentary`. This combination resolved the full collapse —
every class gets non-zero precision/recall — though per-class performance on the minority
classes still falls short of the project's 0.70 bar (see Evaluation below). 12 epochs vs. 6 was
tested explicitly (a free comparison, since `load_best_model_at_end` can't make the *selected*
checkpoint worse) — the difference (macro-F1 0.52 vs. 0.55) was within noise for a 30-example
test set; 12 was kept since it has the fully consistent set of saved artifacts.

## Baseline

- **Model:** Groq `llama-3.3-70b-versatile`, zero-shot, `temperature=0`.
- **Prompt used:**

```
You are classifying reddit user posts from r/cscareerquestions.
Assign each post to exactly one of the following categories.

venting: Primarily expresses emotion or seeks solidarity, with no genuine concrete question and no informational content. Also used as the residual bucket for posts that are emotionally flat but fail both other rules (no real story/data/event, no defended thesis, no primary-point ask) — e.g. a bare market-trivia question with no personal stakes.
Example: Getting rejected at final stage just breaks me. Going through months and multiple rounds just to get rejected in final round sucks.

advice_seeking: Poses a genuine, concrete, actionable question or decision and wants input from the reader.
Example: Fidelity vs Lockheed (New Grad)… Which would be better for overall career growth especially as a first job?

commentary: Either asserts and defends an opinion about the field/market/AI, **or** recounts a specific personal experience, story, data, or news event — without a concrete ask.
Example: tribal knowledge in software engineering has no real solution… What's actually helped is tooling that captures context passively… None of it fully replaces the senior who just knows things though.

Respond with ONLY the label name.
Do not explain your reasoning.

Valid labels:
venting
advice_seeking
commentary
```

- **How results were collected:** the prompt above was sent with each test post's text in a
  user message; the model's raw response was lowercased and matched against the label set
  (longest label first, to avoid partial-string false matches), and unparseable responses were
  excluded from the metrics below.

## Evaluation report

### Overall accuracy

| Model | Accuracy | Macro-F1 |
|---|---|---|
| Zero-shot baseline (Groq) | 0.833 | 0.707 |
| Fine-tuned DistilBERT | 0.700 | 0.570 |

**Success bar (from `planning.md`): all per-class F1 ≥ 0.70, and fine-tuned macro-F1 beats
baseline by ≥ 0.10. Neither is met** — fine-tuned macro-F1 is 0.137 *below* the baseline, not
above it. This is treated as a genuine negative result (see Reflection below), not a bug: the
two confirmed bugs above were found and fixed first, and the remaining gap held up across
multiple epoch settings and the class-weighting fix.

### Per-class metrics

**Baseline (Groq, zero-shot)**

| Label | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| `advice_seeking` | 0.95 | 1.00 | 0.974 | 19 |
| `venting` | 0.60 | 0.50 | 0.545 | 6 |
| `commentary` | 0.60 | 0.60 | 0.600 | 5 |
| **macro avg** | **0.717** | **0.700** | **0.707** | 30 |

**Fine-tuned DistilBERT**

| Label | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| `advice_seeking` | 0.739 | 0.895 | 0.810 | 19 |
| `venting` | 1.00 | 0.333 | 0.500 | 6 |
| `commentary` | 0.400 | 0.400 | 0.400 | 5 |
| **macro avg** | **0.713** | **0.543** | **0.570** | 30 |

### Confusion matrix (fine-tuned model, rows = true, columns = predicted)

| True \ Predicted | `advice_seeking` | `venting` | `commentary` |
|---|---|---|---|
| `advice_seeking` | 17 | 0 | 2 |
| `venting` | 3 | 2 | 1 |
| `commentary` | 3 | 0 | 2 |

See `confusion_matrix.png` for the plotted version.

### Three wrong predictions, analyzed

1. **"Is anyone else seeing fewer junior engineers around? … it feels like there are fewer true
   juniors than there were a few years ago."**
   True: `venting`. Predicted: `advice_seeking` (confidence 0.96).
   This is a textbook rhetorical/solidarity-seeking "anyone else?" framing — explicitly called
   out in `planning.md` as *not* a genuine ask. The model latched onto the surface interrogative
   form and ignored the rhetorical framing.

2. **"Is this career path more about luck than anything else now if we want to do well
   financially? Feeling like I can work very very hard & still would need a lot of luck…"**
   True: `commentary`. Predicted: `advice_seeking` (confidence 0.99).
   This matches `planning.md`'s own worked example almost exactly ("AI will replace all of us
   in 2 years, so should I leave tech?" → rhetorical doom reads as `commentary`, not a genuine
   ask). The model again treated the question mark as decisive rather than judging whether the
   poster actually wants an answer.

3. **"Honestly, F\*\*\* LINKEDIN! Why do we still put up with it!? FAKE COMPANIES AFTER FAKE
   COMPANIES! Just trying to harvest as much of your data as possible…"**
   True: `venting`. Predicted: `commentary` (confidence 0.51 — near coin-flip).
   This is a genuinely hard boundary case, not a clear model error: the rant edges toward an
   implicit claim about LinkedIn ("it harvests your data") that could read as a defended
   position, which is exactly the `venting`↔`commentary` ambiguity `planning.md` anticipated.
   The model's low confidence reflects real uncertainty rather than a confident mistake.

### Sample classifications

| Post (excerpt) | Predicted | Confidence | Correct? |
|---|---|---|---|
| "Is anyone else seeing fewer junior engineers around?…" | `advice_seeking` | 0.96 | No (true: `venting`) |
| "Agent coding boring. Been using agents and now my work feels so boring…" | `advice_seeking` | 0.98 | No (true: `venting`) |
| "A Mid-Level Developer's experience talking with the CTO of an AI-First Company…" | `advice_seeking` | 0.94 | No (true: `commentary`) |
| "Honestly, F\*\*\* LINKEDIN! Why do we still put up with it!?…" | `commentary` | 0.51 | No (true: `venting`) |
| "New grad: Take $100k for 50hr/week job or wait for better offer? Worth risking my mental health?…" | `advice_seeking` | 0.99 | Yes |

The correct, high-confidence example is the kind of post the label was designed for: an explicit
two-option decision ("Take $100k... or wait for better offer?") with no rhetorical hedging and
no competing story/thesis to override it — the ask is unambiguously the post's entire point.
This is the opposite of the wrong predictions above, which all involved a question riding on
top of more substantial emotional or argumentative content; the model handles the unambiguous
case easily and only fails when the surface form (a question) and the actual rhetorical
function (rhetorical/curiosity framing) diverge.

## Reflection

The model did **not** learn the intended distinction — "is this question the post's genuine
primary point, or rhetorical/curiosity framing on top of something else" — it learned a much
shallower proxy: *posts phrased as a question tend to be `advice_seeking`*. The confusion matrix
makes this unusually clean: of the 7 minority-class (`venting`/`commentary`) errors, **6 went
to `advice_seeking`** and only 1 went to the other minority class. `planning.md` anticipated the
opposite failure mode — confusion *between* `venting` and `commentary`, since "both can be
emotionally framed and the boundary is whether real informational content/argument is present."
That confusion barely shows up in practice; the dominant error axis is surface interrogative
form pulling everything toward the majority class, not the venting/commentary content boundary
the label definitions were actually designed around.

This is consistent with the dataset size: with only ~85 `advice_seeking` training examples (and
a presumably high fraction of those being literal, unambiguous asks), the model never saw enough
*contrastive* examples of rhetorical questions paired with non-`advice_seeking` labels to learn
that a question mark alone isn't decisive. The training curve supports this directly — training
loss collapsed to ~0.01 by epoch 8 while validation loss kept climbing from 0.91 to 1.4, the
signature of a model memorizing a small training set rather than learning a generalizable
boundary.

## Spec reflection

**How `planning.md` helped:** the precedence rule (genuine ask → defended position/story →
residual venting) made every annotation decision mechanical once a post was read carefully —
there was no point during labeling where the *rule* itself was ambiguous, even when individual
posts were hard to read. Re-applying that exact rule to the model's wrong predictions during
failure analysis is what made the systematic error pattern visible.

**Where implementation diverged:** `planning.md` predicted `venting`↔`commentary` confusion as
the main expected failure mode. The actual model behavior diverged from that prediction —
errors clustered on a surface-form heuristic (question marks → `advice_seeking`) that the
written spec never anticipated, because the spec describes how a *careful human reader* resolves
ambiguity, not what shortcut a small fine-tune would find first given limited data.

## AI usage

1. **Annotation assistance:** Claude applied the locked label definitions to all 197 posts and
   flagged boundary cases (e.g., the revoked-offer and internship-return-offer posts above) in a
   `notes` field for human review rather than auto-labeling them silently; a human made the
   final call on every escalated case.
2. **Debugging the fine-tuning collapse:** Claude diagnosed the full majority-class collapse in
   the first training run by tracing it to two root causes — `warmup_steps` exceeding total
   training steps, and `metric_for_best_model="accuracy"` rewarding the collapse on an
   imbalanced set — rather than accepting the first plausible explanation (suspected label
   quality). Claude proposed warmup-ratio, macro-F1 selection, and class-weighted loss as fixes;
   each was tested as a single, isolated change and verified against the actual training logs
   and held-out test results before being kept.
3. **Failure analysis:** Claude read all 9 misclassified test posts against the documented
   precedence rule and identified the dominant error pattern (rhetorical-question surface form
   → false `advice_seeking`) rather than relabeling any of the underlying data; that
   pattern-matching was checked against `planning.md`'s own worked examples before being
   reported as a finding.

## Files

- `planning.md` — design spec and annotation decision log.
- `dataset_labeled.json` / `dataset.csv` — labeled dataset (source of truth / Colab export).
- `notebook.ipynb` — fine-tuning + baseline pipeline (Colab, T4 GPU).
- `evaluation_results.json`, `confusion_matrix.png` — model outputs referenced above.

## Demo video

_TODO — link to the 3–5 minute demo video here._
