# TakeMeter — Planning / Spec

> Design document written **before** locking the dataset. `README.md` is the final
> report; this file is the design thinking and the running log of hard annotation
> decisions. Source of truth for label definitions and decision rules.

---

## 1. Community

**Community:** r/cscareerquestions (and adjacent tech-career subreddits). _<!-- TODO: confirm exact subreddit(s) + collection date you pulled from -->_

A high-volume forum where software engineers and CS students post about layoffs, the
AI-driven job market, offers and career pivots, workplace culture, and burnout. The
discourse is **varied in kind, not just topic**: the same thread mixes people venting,
people asking for concrete decision help, people pushing strong opinions about where the
industry is headed, and people recounting what actually happened to them. That variety in
*rhetorical mode* is what makes the posts classifiable — and what the community itself
implicitly sorts by when it decides how to respond (advice vs. solidarity vs. debate).

---

## 2. Labels

We classify the **type of take** — what the poster is *doing* with the post — not the
topic it is about. (Topic taxonomies score suspiciously high and let the fine-tuned model
barely beat the zero-shot baseline; rhetorical mode is harder and more meaningful.)

| Label | Definition |
|---|---|
| `venting` | Primarily expresses emotion or seeks solidarity, with no genuine concrete question and no informational content. Also used as the residual bucket for posts that are emotionally flat but fail both other rules (no real story/data/event, no defended thesis, no primary-point ask) — e.g. a bare market-trivia question with no personal stakes. |
| `advice_seeking` | Poses a genuine, concrete, actionable question or decision and wants input from the reader. |
| `commentary` | Either asserts and defends an opinion about the field/market/AI, **or** recounts a specific personal experience, story, data, or news event — without a concrete ask. |

**Taxonomy note (revised in M3):** the original design used four labels, splitting
`commentary` into `industry_take` (defended opinion) and `experience_sharing` (recounted
story/data, no thesis). On real data these two were each well under the 20% balance target
(7.5% and 9% respectively at 200 posts) even after tightening the `advice_seeking` rule
below — this subreddit simply doesn't produce many bare opinion-pieces or bare-story posts
relative to decision/advice posts. Re-scraping was out of scope, so per the data collection
plan's merge fallback, the two were combined into one `commentary` label covering
non-actionable substantive content (as opposed to `venting`, which is non-actionable and
*non-substantive* — pure emotion/solidarity with no real information). See decisions log.

### Examples (real posts from the dataset)

**`venting`**
- _"Getting rejected at final stage just breaks me. Going through months and multiple rounds just to get rejected in final round sucks."_ (id 6) — emotion, no ask.
- _"Why are companies so evil now? Everyone used to be so nice… Everyone's just scared running for their jobs now."_ (id 1) — rhetorical groan, no genuine question.

**`advice_seeking`**
- _"Fidelity vs Lockheed (New Grad)… Which would be better for overall career growth especially as a first job?"_ (id 27) — concrete decision.
- _"First offer after being laid off for 6 months but the pay isn't quite there… should I just take this job in the meantime for the stability?"_ (id 23) — actionable question.

**`commentary`**
- _"Anyone else just tired of the AI gaslighting? … It's a pattern recognition engine and nothing more… LLMs will always be limited by the data it's trained on."_ (id 5) — defended position about AI.
- _"Is code slopping going to put us all out of a job? … the moral of the story is that all the code slopping… will simply be making more work in the future for true skilled software craftsmen."_ (id 42) — argued thesis.
- _"Robinhood Lays off 10% of staff. [link]"_ (id 4) — shares an event, no ask, no thesis.
- _"tribal knowledge in software engineering has no real solution… What's actually helped is tooling that captures context passively… None of it fully replaces the senior who just knows things though."_ (id 30) — recounts a workplace experience and what helped.

---

## 3. Hard edge cases & decision rules

Many posts combine modes (a story that ends in a question; an opinion wrapped in emotion).
We resolve every post with a single **precedence rule**, applied top-down — the first that
matches wins:

1. **Genuine, concrete, actionable question/decision → `advice_seeking`.** The ask wins
   over a story or an opinion, **but only when the ask is the primary point of the post** —
   the thing the post exists to get answered. *Rhetorical* questions ("anyone else?", "why
   is this happening to me?") do **not** count — only questions the poster actually wants
   answered. A brief, generic tag-on question appended to a substantial story or argued
   opinion ("...anyone else?" / "thoughts?" / "advice?" as a one-line afterthought that
   could be deleted without changing what the post is actually about) does **not** promote
   the post to `advice_seeking` — classify the post by its dominant content (rule 2 or 3)
   instead. (Revised in M3 after the unqualified rule produced a 66% `advice_seeking`
   skew on real data — see decisions log.)
2. **Else, has real informational content — a defended position about the field/market/AI,
   or a recounted specific story/data/event → `commentary`.** A thesis or a concrete story
   wins over bare emotion.
3. **Else (pure emotion/solidarity, no ask, no information) → `venting`.**

### Worked edge cases

- _"I got laid off and I'm devastated, but should I pivot to data eng or stay backend?"_ —
  emotion + concrete decision → **`advice_seeking`** (rule 1, ask wins, and it's the primary
  point of the post, not a tag-on).
- _"Layoffs everywhere, the market is cooked. Anyone else just giving up?"_ — industry
  claim + rhetorical solidarity. "Anyone else giving up" is rhetorical, not a real
  question, and "market is cooked" is an emotional frame, not an argued thesis → **`venting`**.
  (If the poster *argued* why the market is cooked, it would be `commentary`.)
- _"Here's my layoff story… so my take is that loyalty to companies is dead."_ — story +
  thesis → **`commentary`** (rule 2, either is sufficient).
- _"AI will replace all of us in 2 years, so should I leave tech?"_ — strong thesis +
  question. If the question is genuine and is the post's actual point → **`advice_seeking`**;
  if it's rhetorical doom → **`commentary`**. Judge whether the poster actually wants an
  answer, and whether the ask or the thesis is what the post exists for.
- _"[Devastating story about a colleague's layoff], anyone else relate?"_ — the story is
  the substance of the post; "anyone else relate" is a one-line tag-on that doesn't change
  what the post is about → **`commentary`** (rule 2 wins over a non-primary tag-on
  question), not `advice_seeking`.

### Running log of real hard cases decided during annotation (Milestone 3)

- id 29: revoked offer post — story (drug-test rescission) dominant + tag-on "how did you
  handle it" → decided `commentary` because the ask wasn't the post's primary point, per
  the tightened rule 1 (initial pass over-applied advice_seeking to any post with any
  genuine question, producing a 66% skew).
- id 80: AI-devaluation reflection ending "should I just make another one" → decided
  `venting` because the post's actual point is processing feeling replaced by AI, and the
  "should I" is a soft rhetorical aside, not a real open decision.
- id 168: extended job-search venting ending "if anyone has advice... appreciated" →
  decided `venting` because the closing ask is a generic, removable tag-on after an
  extensive emotional dump, not the reason the post exists.
- id 2 (escalated to user): "what's Plan B?" directed at others who claim to have stopped
  coding — decided `venting` because the question is accusatory/rhetorical, not a genuine
  ask for the poster's own decision.
- id 8 (escalated to user): long AI-slop hiring anecdote ending "is this an industry-wide
  issue?" — decided `commentary`→`experience_sharing` (pre-merge) because the specific
  recounted incidents dominate and the closing question is broad/rhetorical rather than an
  argued thesis.
- Systemic decision: after labeling all 200, `industry_take` (7.5%) and `experience_sharing`
  (9%) were both far under the 20% balance target even after tightening rule 1 — re-scraping
  was out of scope, so the two were merged into `commentary` per the data collection plan's
  merge fallback (see §4), moving from a 4-label to a 3-label taxonomy.

### Council pass on `needs_review` (49/200 flagged, post-M3)

A second review pass found 49 posts flagged `needs_review`, clustering into three patterns.
Run through a structured council to decide which to fix vs. accept as documented limitation:

- **Bare-curiosity questions defaulting to `venting`** (~11 posts: no story, no thesis, no
  personal stakes, and often no real emotional content either) — **accepted as-is**. This is
  a residual-bucket usage of `venting`, now made explicit in the label definition above,
  rather than a per-post relabel.
- **Hedged thesis disguised as a question** (`commentary` boundary, id 35 was the test case)
  — **left as currently labeled** (not individually relabeled); same residual-bucket
  reasoning applies and re-opening this boundary post-by-post was judged lower leverage than
  the `advice_seeking` fix below.
- **`advice_seeking` applied under two different standards** — some posts got
  `advice_seeking` for having *any* genuine non-rhetorical question (ids 18, 20); others
  (ids 29, 105, 164, 168) were held to the written rule that the ask must be the post's
  *primary point*. Resolved in favor of the stricter, already-precedented standard:
  - id 18 (internship return-offer story, closing question asks about *others'* outcomes,
    not a pending decision) → reclassified `advice_seeking` → `commentary` (rule 2,
    recounted specific personal experience).
  - id 20 (Palantir reputation/stigma, no story, no pending decision, solidarity-seeking) →
    reclassified `advice_seeking` → `venting`.
- **Meta-thread template posts**: ids 128 (Friday Rant Thread), 155 (Resume Sharing Thread),
  189 (Interview Discussion Thread) were confirmed to be recurring stickied threads with no
  individually-authored content, not real posts. **Dropped from the dataset** (200 → 197);
  re-scraping for backfill was judged not worth it for 3 posts, and balance still holds
  (`advice_seeking` 61.9%, `venting` 20.8%, `commentary` 17.3%).
- id 65 (self-harm hyperbole, "404 myself by my 30th bday") and id 146 (discloses
  bipolar/SSDI history) — sensitivity flags unrelated to the label itself. Both kept as-is;
  the rhetorical-mode classification isn't in question and the language reflects this
  subreddit's actual register.

---

## 4. Data collection plan

- **Source:** ~200 public posts already collected from the tech-career community above
  (titles + self-text). Public content only; no private channels.
- **Files & formats:** the labeled **JSON (`dataset_labeled.json`) is the working source of
  truth** — rich schema (`id, text, label, notes`, + optional `needs_review`), edited in
  place during annotation. **`dataset.csv` (`text,label,notes`) is a derived export**,
  regenerated from the JSON only for the Colab upload (the notebook ingests CSV).
- **Per label:** target ≥ 20% each, no label > 70%. Final distribution (3-label, after the
  M3 merge): `advice_seeking` 62.0%, `venting` 21.5%, `commentary` 16.5%. The hard cap is
  comfortably met; `commentary` sits just under the 20% target, accepted as a real property
  of this dataset rather than re-running the merge again.
- **Re-labeling:** the original collection used a topic taxonomy; we re-label all 200
  against the rhetorical-mode definitions above. AI assists (see AI Tool Plan); a human
  spot-checks and owns every boundary call.
- **If a label is underrepresented after 200:** because re-scraping is out of scope, the
  fallback is to **merge the two closest modes**. Applied in M3: `industry_take` (7.5%) and
  `experience_sharing` (9%) were both far under target even after tightening the
  `advice_seeking` rule, so they were merged into `commentary`, moving the taxonomy from 4
  labels to 3.

---

## 5. Evaluation metrics

- **Overall accuracy** — headline number, but insufficient alone: a model can hit high
  accuracy by riding the majority class on an imbalanced set.
- **Per-class precision / recall / F1** — needed because the classes are subjective and
  unevenly sized; F1 per label tells us whether each *boundary* was learned, not just the
  easy ones. We watch recall on the rarer modes especially.
- **Macro-F1** — unweighted mean across classes, so a collapsed minority class can't hide
  behind a strong majority class. This is our primary single comparison number.
- **Confusion matrix** — to see *which* pair is confused (we expect `commentary` ↔
  `venting`, since both can be emotionally framed and the boundary is whether real
  informational content/argument is present), which is directly actionable.
- Both models (Groq baseline, fine-tuned DistilBERT) are scored on the **same locked test
  set** so the comparison is honest.

---

## 6. Definition of success

The classifier is genuinely useful if, on the held-out test set:

- **All per-class F1 ≥ 0.70**, AND
- **Fine-tuned macro-F1 beats the Groq zero-shot baseline by ≥ 0.10.**

The second clause is the real bar: it proves fine-tuning *learned* the community's
rhetorical boundaries rather than restating what a 70B model already knows zero-shot. If
accuracy lands > 0.95 we treat it as a red flag and check for label leakage or labels that
are secretly topic-shaped rather than mode-shaped.

---

## AI Tool Plan

**1. Label stress-testing.** Before locking, give an LLM the label definitions + precedence
rule and ask it to generate 5–10 posts that sit on the `commentary`/`venting` and
`venting`/`advice_seeking` boundaries. If any can't be classified cleanly under the rule,
tighten the definitions before annotating. (Done in design for the original 4-label set;
the M3 merge to 3 labels reused the same stress-testing logic on the `commentary` boundary.)

**2. Annotation assistance.** The 200 posts are **LLM pre-labeled, then human-reviewed**.
Claude applies the locked definitions to all 200 and escalates genuine boundary cases; the
human spot-checks and makes the final call on escalations. Every AI-assigned label is
reviewable — no skim-labeling. This is disclosed in the `README.md` AI-usage section, and
the `notes` column flags which rows were borderline.

**3. Failure analysis.** After evaluation, paste the misclassified test examples into an
LLM and ask it to find patterns (a recurring confused pair, post length, sarcasm,
short/low-information posts). Then **re-read the examples to verify each pattern myself**
and record what held up vs. what I discarded — the LLM proposes, the human confirms.
