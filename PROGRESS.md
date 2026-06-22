# PROGRESS — TakeMeter

> Live status + exact next action. Update this before ending any session or clearing
> context. A cold session should be able to resume from the "Next action" line alone.

## Current state

- **Milestone:** 6 — README written; demo video still outstanding.
- **Next action:** Record the 3–5 minute demo video (3–5 posts classified live with
  confidence visible, one correct + one incorrect prediction narrated, brief README
  walkthrough), then submit via the Course Portal checklist in `week3_project.md`.
- **M5 resolved:** first fine-tuning attempt collapsed onto the majority class
  (`advice_seeking` predicted for 100% of test posts). Root causes: `warmup_steps=50`
  exceeded the ~27 total optimizer steps the dataset produces, so the LR schedule never
  finished ramping; `metric_for_best_model="accuracy"` then rewarded that collapse on the
  62/21/17-imbalanced val set. Fixed via `warmup_ratio=0.1`, macro-F1 selection, and
  class-weighted cross-entropy loss — collapse resolved (every class gets non-zero
  precision/recall), but final fine-tuned macro-F1 (0.570) still falls short of the Groq
  baseline (0.707) by 0.137, missing the project's success bar. Tested 6 vs. 12 epochs
  (difference within noise on a 30-example test set); kept 12. Treated as a genuine
  negative result, not a bug — see `README.md` Evaluation/Reflection sections.
- **Failure analysis (done):** read all 9 misclassified test posts against the
  `planning.md` precedence rule. Dominant pattern: 6 of 7 minority-class errors are
  `venting`/`commentary` posts with rhetorical or bare-curiosity questions misclassified as
  `advice_seeking` — the model learned "question mark → advice_seeking" as a surface
  shortcut instead of judging whether the ask is genuine/primary-point. Confirmed against
  posts that closely match `planning.md`'s own worked examples (e.g. the "rhetorical doom"
  case). This contradicts `planning.md`'s anticipated `venting`↔`commentary` confusion,
  which barely appears in the actual confusion matrix.
- **README.md (done):** community/taxonomy, data collection, fine-tuning + baseline setup,
  full evaluation report (per-class metrics both models, confusion matrix as markdown
  table, 3 analyzed wrong predictions, sample-classifications table), reflection, spec
  reflection, AI usage section — all written.
- **Files:** `evaluation_results.json` (accuracy-only, original spec format) and
  `evaluation_results_expanded.json` (full per-class + confusion matrix, what `README.md`
  is built from) both kept on disk per user's choice.
- **M1–M3 done:** dataset collected, labeled, and re-labeled against the rhetorical-mode
  taxonomy. M3 merged a 4-label design (`industry_take` + `experience_sharing` both far
  under the 20% balance target, 7.5%/9%) into the current 3-label set.
- **Post-M3 council pass (done):** ran the 49-post `needs_review` backlog through a
  structured council. Resolved:
  - Tightened the `advice_seeking` standard — the ask must be the post's primary point, not
    just genuine. Reclassified ids 18, 20 (`advice_seeking` → `commentary`/`venting`).
  - `venting`'s definition now explicitly covers its residual-bucket usage (bare,
    emotionally-flat questions with no story/thesis/actionable ask) — no individual posts
    relabeled for this pattern; documented instead.
  - Dropped 3 meta-thread template posts (ids 128, 155, 189 — recurring stickied threads,
    no individually-authored content). **Dataset is now 197 examples**, not 200; no
    backfill (re-scraping out of scope). Balance still holds: `advice_seeking` 61.9%,
    `venting` 20.8%, `commentary` 17.3%.
  - id 65 (self-harm hyperbole) confirmed as-is, label unaffected. id 146 (disability/SSDI
    disclosure) confirmed as-is.
  - Full reasoning logged in `planning.md` under "Council pass on `needs_review`".
  - `dataset_labeled.json` and `dataset.csv` regenerated to match.
- **M4 in progress:** success bar is per-class F1 ≥ 0.70 and fine-tuned macro-F1 beating
  baseline by ≥ 0.10; accuracy > 0.95 is a red flag for leakage.

## Milestone roadmap

- **M5:** fine-tune DistilBERT in Colab, compare to Groq baseline, produce
  `evaluation_results.json` + `confusion_matrix.png`.
- **M6:** failure analysis (LLM proposes patterns in misclassified test examples, human
  verifies) + final `README.md`.

(Original dataset used a 3-topic-label taxonomy; superseded by the rhetorical-mode labels
above as of M3.)
