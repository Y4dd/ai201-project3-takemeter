# CLAUDE.md — TakeMeter (Project 3)

## Re-hydrate first (every session)

Before doing anything, read **`PROGRESS.md`** then **`planning.md`** to restore state.
`PROGRESS.md` tells you the current milestone and the exact next action; `planning.md`
holds the locked label definitions and decision rules. Do not re-derive decisions that are
already recorded there.

## What this project is

**TakeMeter** fine-tunes `distilbert-base-uncased` to classify the **type of take** in a
tech-career subreddit (r/cscareerquestions and similar), then compares it honestly to a
Groq `llama-3.3-70b-versatile` zero-shot baseline on the same test set.

We classify **rhetorical mode, not topic.** Three labels (full defs + precedence rule in
`planning.md`; revised from an original four-label design in M3 after `industry_take` and
`experience_sharing` both landed far under the 20% balance target on real data and were
merged):

- `venting` — emotion / solidarity, no genuine ask, no real informational content
- `advice_seeking` — genuine, concrete, actionable question or decision that's the post's
  primary point (not a tag-on question appended to a story/opinion)
- `commentary` — defended opinion about the field/market/AI, **or** recounts a specific
  story/data/event, without a concrete ask

**Precedence (resolves overlaps):** genuine primary-point question → `advice_seeking`;
else defended position or recounted story/data/event → `commentary`; else → `venting`.

## Tech stack

- Base model: `distilbert-base-uncased` (HuggingFace)
- Fine-tuning + baseline: **Google Colab, T4 GPU** (the starter notebook)
- Baseline LLM: Groq `llama-3.3-70b-versatile` (zero-shot)
- Libraries: `transformers` + `datasets` + `scikit-learn`

## Files & responsibilities

| File | Role |
|---|---|
| `planning.md` | Design spec + running log of hard annotation decisions. Source of truth for labels/rules. |
| `dataset_labeled.json` | **Source of truth for the dataset** — rich schema (`id, text, label, notes`, + optional `needs_review` for escalations). We re-label and edit here. |
| `dataset.csv` | **Derived export for the Colab upload only** — `text,label,notes`, regenerated from the JSON. Do **not** pre-split (notebook does 70/15/15). |
| `dataset.json` | Original 3-topic-label collection (superseded; raw text source). |
| `PROGRESS.md` | Live status + exact next action. The re-hydration anchor across context resets. |
| `README.md` | Final polished report for a fresh reader (built in Milestone 6). |
| `evaluation_results.json`, `confusion_matrix.png` | Colab outputs, committed to the repo. |

## Hard constraints

- **197 examples** (3 meta-thread template posts dropped post-M3, see planning.md), balance: no label > 70%, target ≥ 20% each.
- **Mutual exclusivity** via the precedence rule — exactly one label per post.
- The JSON (`dataset_labeled.json`) is the working source of truth; `dataset.csv` is a
  regenerated export with schema exactly `text,label,notes` for the notebook.
- **Never commit `GROQ_API_KEY`** — it goes in Colab Secrets only.
- Success bar (from `planning.md`): all per-class F1 ≥ 0.70 **and** fine-tuned macro-F1
  beats baseline by ≥ 0.10. Accuracy > 0.95 is a red flag — check for leakage.

## Workflow rules

- **Context discipline (per milestone).** After finishing a milestone, update
  `PROGRESS.md` and **clear context (`/clear`)** before starting the next one. The user may
  also reset mid-milestone when context grows long — **always update `PROGRESS.md` before
  any reset** so the next session re-hydrates from disk (filesystem-as-memory). Keep
  `PROGRESS.md`'s "next action" line precise enough that a cold session can resume from it.
- **Division of labor.** Claude produces local artifacts (planning, labeling → CSV,
  label_map + Groq prompt text, README, failure analysis). The **user** runs everything in
  Colab (upload CSV, baseline, fine-tune, download outputs) and records the demo. Do **not**
  attempt to run training or the Groq baseline locally.
- **Annotation honesty.** Every AI-applied label must be reviewable. Flag boundary cases in
  `notes` and escalate them; never skim-label in bulk.
- **Source-of-truth discipline.** `planning.md` = design decisions; `README.md` = final
  report; `PROGRESS.md` = status + next action. If a label definition changes, update
  `planning.md` *and* re-check every affected label.
