# PROGRESS — TakeMeter

> Live status + exact next action. Update this before ending any session or clearing
> context. A cold session should be able to resume from the "Next action" line alone.

## Current state

- **Milestone:** 4 — Baseline (Colab/Groq)
- **Next action:** User runs the starter Colab notebook Sections 1–2 + 5 using
  `dataset.csv` (now 3-label: `advice_seeking` / `venting` / `commentary`) against the Groq
  `llama-3.3-70b-versatile` zero-shot baseline. Record baseline accuracy + per-class metrics
  and note where it struggles, especially on `commentary` given its smaller N (33/200).
- **Blockers:** none.

## Milestone checklist

- [x] **M1 — Community & labels.** Tech-career subreddit; pivoted from topic labels to a
  rhetorical "type of take" taxonomy.
- [x] **M2 — Spec (`planning.md`).** All six sections + AI Tool Plan written. Precedence
  decision rule locked. `CLAUDE.md` + `PROGRESS.md` created.
- [x] **M3 — Annotate dataset.** All 200 posts re-labeled in `dataset_labeled.json` against
  the rhetorical-mode taxonomy. Precedence rule 1 (`advice_seeking`) tightened mid-pass
  after an unqualified "ask wins" reading produced a 66% skew — re-applied so a tag-on
  question no longer promotes a story/opinion-dominant post. Even after tightening,
  `industry_take` (7.5%) and `experience_sharing` (9%) stayed far under the 20% balance
  target, so per the merge fallback they were combined into one `commentary` label,
  moving the taxonomy from 4 labels to 3. Final distribution: `advice_seeking` 62.0%,
  `venting` 21.5%, `commentary` 16.5%. ≥3 hard cases logged in `planning.md` §3 running
  log. `dataset.csv` exported (`text,label,notes`, 200 rows).
- [ ] **M4 — Baseline (Colab/Groq).** Run Sections 1–2 + 5; record baseline accuracy +
  per-class metrics; note where it struggles.
- [ ] **M5 — Fine-tune (Colab).** Run Sections 3–4–6; document one hyperparameter decision;
  download `evaluation_results.json` + `confusion_matrix.png`.
- [ ] **M6 — Evaluate, document, record.** `README.md` (both models' metrics, markdown
  confusion matrix, 3 analyzed failures, sample-classifications table, reflections, AI
  usage); record 3–5 min demo; init + commit GitHub repo.

## Decisions log

- **Taxonomy:** rhetorical mode, not topic. Started at 4 labels, merged to 3
  (`industry_take` + `experience_sharing` → `commentary`) in M3 once real-data balance
  numbers came in — see `planning.md` §2–3 for full rationale and worked cases.
- **Re-labeling division:** Claude auto-labels + escalates boundaries; user spot-checks.
  50 posts flagged `needs_review` in `dataset_labeled.json` for spot-check, including two
  meta/template thread posts (IDs 128, 155, 189) worth considering for exclusion, and one
  post (ID 65) flagged for sensitive self-harm language independent of its rhetorical-mode
  label.
- **Context resets:** per-milestone (mandatory) + ad-hoc when long; update this file first.
- **Success bar:** all per-class F1 ≥ 0.70 AND fine-tuned macro-F1 ≥ baseline + 0.10. Known
  risk: `commentary` has only 33 examples (~5 in a 15% test split), so its F1 will be a
  noisy estimate even if the model performs well — flag this honestly in `README.md` rather
  than over-reading the number.
- **Hyperparameter (M5):** TBD — likely epochs 3→4 (small, harder, subjective set) or class
  weighting given the `commentary` minority class. Record the final choice here.

## Artifacts

- `planning.md` ✅ · `CLAUDE.md` ✅ · `PROGRESS.md` ✅
- `dataset_labeled.json` ✅ source of truth, fully re-labeled (3-label taxonomy) ·
  `dataset.csv` ✅ derived export (`text,label,notes`, 200 rows) ·
  `evaluation_results.json` / `confusion_matrix.png` ⏳ (M5) · `README.md` ⏳ (M6)
- `dataset.json` — original 3-topic-label collection, superseded as a label source; text
  reused for the re-label.
