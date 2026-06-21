# Project 3: TakeMeter

**Estimated time:** ~9–11 hours total
**Due:** Monday, June 22nd at 2:59 AM EDT

## Overview

Online communities run on opinions — NBA subreddits, music theory Discord servers, reality TV recap forums. The quality of those takes varies enormously: some are insightful, some are hyperbole, some are just noise. But what makes a good take is genuinely hard to define — it's specific to the community, the context, and the moment.

You'll build **TakeMeter**: a fine-tuned text classifier that evaluates discourse quality in an online community of your choosing. You define the labels, collect and annotate real posts, fine-tune a model, and then honestly compare it to a zero-shot baseline.

The hardest part isn't the training pipeline — it's label design. Deciding what you're measuring, what counts as an example, and how to handle edge cases. By the end, you'll understand what it means for a model to "learn" something, and how often that differs from what you intended it to learn.

---

## Learning Goals

- Design a label taxonomy for a classification task, including edge case handling
- Curate and annotate a training dataset from real-world text
- Run a fine-tuning pipeline and produce a usable model
- Evaluate model performance with appropriate metrics and interpret failure modes
- Articulate the gap between what a model learns and what you intended it to learn

---

## Tech Stack

| Component         | Tool                                      | Notes                                             |
|-------------------|-------------------------------------------|---------------------------------------------------|
| Base model        | `distilbert-base-uncased`                 | HuggingFace — free, no account needed             |
| Fine-tuning       | Google Colab (free T4 GPU)                | ~5–15 min training on 200 examples                |
| Training libraries| `transformers` + `datasets` + `scikit-learn` | Pre-installed on Colab                         |
| Baseline LLM      | Groq `llama-3.3-70b-versatile`            | Free tier — same account as Projects 1–2          |

### Setup

1. **Starter notebook:** Open the [TakeMeter starter Colab notebook](https://colab.research.google.com/drive/1ilOny04QwR6CRUYLKvFycwzDsQLdPypI?usp=sharing) → **File → Save a copy in Drive**. The notebook handles the training loop, metrics, and confusion matrix. Your job: fill in your label map, upload your CSV, and write your Groq prompt.

2. **Set runtime:** Go to **Runtime → Change runtime type → T4 GPU → Save**. Do this before running any cells.

3. **Add Groq API key via Colab Secrets** (never paste it directly into a cell you'll commit):
   - Click the 🔑 icon in the left sidebar
   - Add a secret named `GROQ_API_KEY`
   - Enable notebook access for the secret

4. **Create a GitHub repo** for everything outside the notebook: `planning.md`, labeled dataset CSV, README, and Colab output files (`evaluation_results.json`, `confusion_matrix.png`). Name it something like `ai201-project3-takemeter`.

---

## Required Features

### 1. Label Taxonomy (2–4 labels)

Define 2–4 labels that capture meaningful distinctions in your community's discourse. Labels must be:

- **Mutually exclusive** — a post belongs to exactly one label
- **Exhaustive enough** — you can label at least 90% of posts without a catch-all "other" bucket
- **Grounded in community norms** — the distinction matters to people who actually participate there

Document your labels, definitions, and examples in `planning.md` and `README.md`.

#### What makes a strong taxonomy

**Weak (too vague):**
- `good` — a quality post
- `bad` — a low-quality post

"Quality" is subjective and unspecifiable. Two annotators will apply it differently.

**Strong (precise and grounded):**
- `analysis` — makes a structured argument backed by statistics, historical comparison, or tactical observation. Evidence is specific and verifiable.
- `hot_take` — a bold, confident opinion stated without supporting evidence. Asserts rather than argues.
- `reaction` — an immediate emotional response to a specific event. Little to no argument; expressing a feeling in the moment.

These work because the decision boundary can be stated in a sentence, two people would agree on most examples, and the distinctions reflect how the community actually talks about post quality.

**Signs your labels are too vague:**
- Relying on subjective words without definition: "insightful," "toxic," "engaging"
- Labels that overlap: a post can reasonably belong to two labels
- One label captures 80%+ of posts

#### Handling ambiguous posts

Some posts genuinely sit at the boundary between two labels. That's not a flaw — it means your taxonomy needs an explicit decision rule.

**Example:** *"LeBron is overrated — his playoff win rate against top-seeded opponents is below .500."*
Is this `hot_take` (bold claim, accusatory framing) or `analysis` (cites a stat)?

**Decision rule:** If the evidence would support the claim even if you removed the opinion framing, label it `analysis`. If the evidence is cherry-picked or decorative — just enough to sound credible but not genuinely reasoning — label it `hot_take`. The one-stat post above is borderline; the framing is accusatory and the stat is selected for effect. → `hot_take`.

Before committing to your labels, find one ambiguous post in your community and write the decision rule you'll use. This is the most valuable design work you'll do before annotating 200 examples.

---

### 2. Annotated Dataset (≥200 examples)

Collect and label at least 200 posts or comments from your community. Requirements:

- **Format:** Single CSV file with columns `text`, `label`, and optionally `notes` for difficult cases
- **Split:** Do not pre-split — the notebook handles this automatically (70% train / 15% validation / 15% test)
- **Balance:** No single label should exceed 70% of the dataset. If one does, collect more examples from underrepresented labels before moving on.
- **Sources:** Public posts only — Reddit, public Discord servers, fan wikis, sports comment sections. No private channels or authenticated content.

Document in `README.md`: where you collected the data, your labeling process, label distribution (count per label), and at least 3 examples you found genuinely difficult to label and what you decided.

---

### 3. Fine-Tuning Pipeline

Fine-tune `distilbert-base-uncased` (or another pre-trained model of your choice) on your labeled dataset using the starter Colab notebook.

Document in `README.md`: the base model, training approach, and at least one hyperparameter decision you made (e.g., learning rate, number of epochs, batch size).

Default notebook settings: 3 epochs, learning rate 2e-5, batch size 16.

---

### 4. Baseline Comparison

Before fine-tuning, run a zero-shot baseline using Groq's `llama-3.3-70b-versatile`. Prompt it to classify each test example with no task-specific training.

Your evaluation report must show both models' performance on the same test set. This is not a formality — it tells you whether fine-tuning actually helped and by how much.

**Prompt requirements:** Include your label definitions and instruct the model to output only the label name. The notebook's parsing logic depends on clean, consistent responses. If more than ~10% of responses are unparseable, tighten your prompt's output format instruction.

---

### 5. Evaluation Report

Report the following in `README.md` for both models:

- Overall accuracy
- Per-class metrics: precision, recall, and F1 for each label
- Confusion matrix written as a **markdown table** directly in the README (not just the image)
- At least 3 specific examples the fine-tuned model got wrong, with analysis of why each failed
- Sample classifications: a markdown table of 3–5 posts run through the fine-tuned model showing predicted label and confidence score; at least one correct prediction with a sentence explaining why it's reasonable
- Reflection: what the model captured vs. what you intended it to capture

#### Reading evaluation output

**Per-class metrics:**
- **Precision** = of all examples *predicted* as this label, what fraction actually were? High precision + low recall → model is conservative, misses many real examples.
- **Recall** = of all examples that *truly are* this label, what fraction did the model catch? High recall + low precision → model over-predicts this label.
- **F1** = harmonic mean of precision and recall. Most useful single number per class.

**Performance interpretation:**

| Scenario                          | What it means                                                        |
|-----------------------------------|----------------------------------------------------------------------|
| All per-class F1 ≥ 0.70           | Model is learning all distinctions well                              |
| One class F1 ≈ 0, others fine     | Model can't learn that boundary — check labels and training examples |
| All classes F1 similar and low    | Task may be too hard for 200 examples, or labels are inconsistent    |
| Fine-tuned barely beats baseline  | Fine-tuning added little — labels may be too easy or too noisy       |

**Confusion matrix:** Rows = true labels, columns = predicted labels. Diagonal = correct predictions. A large off-diagonal number at (row=`analysis`, col=`hot_take`) means the model predicts `hot_take` when the true label is `analysis` — a specific, actionable pattern.

#### Failure analysis questions

Don't just list wrong predictions — use these to go deeper:

- **Which labels are being confused?** Is there one pair that accounts for most errors? A directional pattern tells you exactly which boundary the model hasn't learned.
- **Why is that boundary hard?** Ambiguous language, sarcasm, short posts, topic signaling one label but structure signaling another?
- **Is this a labeling problem or a data problem?** If you labeled consistently but the model still fails, the issue is training data distribution or the boundary itself. If you labeled similar posts differently, it's annotation inconsistency.
- **What would fix it?** More examples for the confused class? A tighter label definition? More diverse examples showing the hard case explicitly?

---

## Stretch Features

Update `planning.md` before starting any of these.

- **Inter-annotator reliability:** Have at least one other person label 30+ examples independently. Report your agreement rate (Cohen's kappa or simple percentage agreement). Analyze where you disagreed.
- **Confidence calibration:** Report whether the model's confidence scores are meaningful — does a 90% confident prediction actually get it right more often than a 60% confident one?
- **Error pattern analysis:** Identify a systematic pattern in the errors (e.g., "the model consistently misclassifies sarcastic posts" or "it can't distinguish X from Y when the post is short").
- **Deployed interface:** Build a simple interface that accepts a new post, runs it through the classifier, and displays the label and confidence. Commit the code and document how to run it.

---

## Milestones

### Milestone 1 — Choose Your Community and Define Your Labels
**⏰ ~45 min**

1. Choose one online community with active, text-heavy, varied-quality discourse. You need at least 200 collectible public posts. Good options:
   - Sports: [r/nba](https://reddit.com/r/nba), [r/soccer](https://reddit.com/r/soccer), [r/fantasyfootball](https://reddit.com/r/fantasyfootball) — "hot take vs. analysis" is a real distinction
   - Music: [r/LetsTalkMusic](https://reddit.com/r/LetsTalkMusic), [r/indieheads](https://reddit.com/r/indieheads) — "opinion vs. argument"
   - TV/Film: [r/television](https://reddit.com/r/television), [r/TrueFilm](https://reddit.com/r/TrueFilm) — reaction to critique spectrum
   - Gaming: [r/smashbros](https://reddit.com/r/smashbros), [r/leagueoflegends](https://reddit.com/r/leagueoflegends) — tips/strategy vs. hype

2. Read 30–40 actual posts before committing to labels. Don't design from memory — see what patterns emerge in the real text.

3. Define 2–4 labels. For each, write: a one-sentence definition, 2 clear example posts, and 1 post you're unsure about. The uncertain case is the most important — it forces you to sharpen the boundary before annotating 200 examples.

4. Check for mutual exclusivity: can you assign a random post to exactly one label without ambiguity most of the time? If two labels overlap significantly, merge them or redefine the boundary.

5. Write a 2–3 sentence description of your community, your labels, and why these distinctions matter to people there. You'll use this in `planning.md`.

**Checkpoint:** You can state your 2–4 labels with one-sentence definitions and 2 concrete examples each. You can name the hardest anticipated edge case and explain how you'll handle it.

---

### Milestone 2 — Write Your Spec (`planning.md`)
**⏰ ~45 min**

Write `planning.md` before collecting a single labeled example. Design the structure yourself — no template. At minimum, address all six questions below with specific, non-placeholder answers.

**Required sections:**

1. **Community** — What community did you choose and why? What makes the discourse varied enough to classify?

2. **Labels** — What are your 2–4 labels? Define each in a complete sentence. Include 2 example posts per label.

3. **Hard edge cases** — What type of post will be genuinely ambiguous between two labels? What's your decision rule?

4. **Data collection plan** — Where will you collect examples? How many per label? What will you do if a label is underrepresented after 200 examples?

5. **Evaluation metrics** — Which metrics will you use and why? (Accuracy alone is not sufficient — explain what else you need and why.)

6. **Definition of success** — What performance would make this classifier genuinely useful? Define a specific threshold, not just "it should work well."

**AI Tool Plan section** (also required in `planning.md`):

- **Label stress-testing:** Give the AI your definitions and edge case description; ask it to generate 5–10 posts that sit at the boundary between two labels. If you can't classify them cleanly, tighten your definitions before annotating 200 examples.
- **Annotation assistance:** Will you use an LLM to pre-label examples before reviewing? If yes, note which tool and how you'll track pre-labeled examples for disclosure.
- **Failure analysis:** Plan to paste misclassified examples into an AI tool and ask it to identify patterns before writing your evaluation. Note what you'll look for and how you'll verify the patterns yourself.

**Checkpoint:** `planning.md` has all six sections with substantive answers. Label definitions are precise enough that two people would agree on most examples. Success criteria define a specific performance threshold. AI Tool Plan covers all three areas.

---

### Milestone 3 — Collect and Annotate Your Dataset
**⏰ ~3–4 hours**

1. Collect at least 200 posts or comments from your community. Manual collection (copy-paste into a spreadsheet) takes ~1–2 hours and keeps you close to the data. Scraping is fine if you're comfortable with it, but don't let data collection become a coding project.

2. Save in a single **CSV file** with columns: `text`, `label`, and optionally `notes`. Do not pre-split — the notebook handles the 70/15/15 split automatically.

3. (Optional) Use an LLM to pre-label a batch before reviewing. Provide your `planning.md` label definitions and unlabeled posts; ask it to assign one label per post. You **must** review and correct every pre-assigned label — skimming without genuine review produces noisy training data. Disclose in your AI usage section.

4. Label each example using your `planning.md` definitions. Read each post — don't skim in bulk. Keep a running list of cases that gave you pause: the post, which labels it could belong to, and what you decided.

5. After labeling, count examples per label. If any label exceeds 70% of the dataset, collect more examples from underrepresented labels before moving on.

**Checkpoint:** ≥200 labeled examples in a single CSV. No label above 70%. At least 3 difficult-to-label examples documented with your decisions (add these to the Hard Edge Cases section of `planning.md`).

---

### Milestone 4 — Run Your Baseline
**⏰ ~1 hour**

Run the zero-shot baseline **before** fine-tuning, on your locked test set.

> **Note:** Section 5 (baseline) requires variables from Sections 1 and 2. Run those first even though you're not fine-tuning yet.

1. Open your Colab copy. Confirm runtime is **T4 GPU**.

2. **Run Section 1:** Define your label map and upload your labeled CSV. The notebook prompts for a file upload — no manual Google Drive placement needed. If your session disconnects, re-upload and re-run Sections 1 and 2.

3. **Run Section 2:** The notebook splits your dataset (70/15/15) and tokenizes all splits. Review the split sizes and label distribution.

4. **Run Section 5:** Add your `GROQ_API_KEY` (via Secrets or directly in the cell — never commit it). Write your classification prompt: include your label definitions and instruct the model to output only the label name. If >10% of responses are unparseable, revise the output format instruction.

5. Note where the baseline struggles. Are there specific labels it consistently confuses? Write down your hypothesis — you'll test it after fine-tuning.

**Checkpoint:** You have baseline accuracy and per-class metrics on your test set. You have not yet run the fine-tuned model on this test set. Results are saved for use in your evaluation report.

---

### Milestone 5 — Fine-Tune Your Model
**⏰ ~1.5–2 hours**

> **If your Colab runtime reset since Milestone 4:** Re-upload your CSV, re-run Sections 1 and 2, and re-run Section 5 (re-add your Groq key + prompt) before continuing. Section 6's comparison needs the baseline numbers from Section 5.

1. **Run Section 3:** Loads `distilbert-base-uncased` and fine-tunes on your training data. Takes **5–15 minutes** on T4. Defaults: 3 epochs, learning rate 2e-5, batch size 16. If you change any hyperparameters, note what and why — this goes in your README.

2. **Run Section 4:** Evaluates the fine-tuned model on your test set, prints per-class metrics, and generates `confusion_matrix.png`. Review the wrong predictions and pick 3 to analyze in depth.

3. **Run Section 6:** Prints the baseline-vs-fine-tuned comparison and writes `evaluation_results.json`.

4. **Download** `evaluation_results.json` and `confusion_matrix.png` from the Colab Files panel (right-click → Download) and commit them to your GitHub repo.

**Checkpoint:** Fine-tuning completed without error. You have evaluation results for the fine-tuned model and can compare them directly to your Milestone 4 baseline. If the fine-tuned model performs worse than the baseline across the board, investigate before writing your report — check for label leakage, class imbalance, or a training bug.

---

### Milestone 6 — Evaluate, Document, and Record
**⏰ ~1–2 hours**

#### File responsibilities

- **`planning.md`** = design thinking *before and during* the project: label definitions, edge case rules, data collection plan, evaluation metrics reasoning, AI tool plan, hard annotation decisions. Most of this was written in Milestones 1–2.
- **`README.md`** = final polished report *for a reader who hasn't seen `planning.md`*: what you built, your results, and your analysis. It can lightly reference `planning.md` but must be complete on its own.

#### Steps

1. Before writing your analysis, paste your misclassified examples into Claude or another LLM and ask it to identify common themes (similar post length, sarcasm, a specific label pair that keeps getting confused, short or low-information posts). Then verify those patterns yourself by re-reading the examples. Include what you found — and what you had to correct or discard.

2. Write your evaluation report in `README.md`:
   - Overall accuracy for both models
   - Per-class metrics (precision, recall, F1) for both models
   - Confusion matrix for the fine-tuned model **written as a markdown table** (not just the image)
   - ≥3 specific wrong predictions with analysis using the failure analysis questions above
   - Sample Classifications table: 3–5 posts with predicted label and confidence; ≥1 correct example with a sentence explaining why

3. Write your reflection: what did the model capture vs. what you intended? This is distinct from listing wrong predictions — it's a higher-level observation about the gap between your label definitions and the model's actual decision boundary.

4. Write your spec reflection: one way `planning.md` helped guide your implementation, and one way your implementation diverged from it and why.

5. Write your AI usage section: at least 2 specific instances — what you directed the AI to do, what it produced, and what you changed or overrode. Disclose any annotation assistance.

6. Record a **3–5 minute demo video** showing:
   - 3–5 posts classified by your fine-tuned model (label and confidence visible)
   - One correct prediction narrated with explanation
   - One incorrect prediction narrated with explanation of what went wrong
   - Brief walkthrough of your evaluation report

**Checkpoint:** Evaluation report has both models' per-class metrics, a markdown confusion matrix, and 3 analyzed failures. Reflection addresses the gap between intended and learned behavior. README covers all required sections. Demo recorded.

---

## Submission Checklist

Submit via the Course Portal:

- [ ] Link to your GitHub repository
- [ ] `planning.md` in repo root — written before data collection, updated before any stretch features
- [ ] Labeled dataset CSV in the repo (or linked from README)
- [ ] `evaluation_results.json` and `confusion_matrix.png` committed to repo
- [ ] `README.md` containing:
  - [ ] Community choice and reasoning
  - [ ] Label taxonomy: definitions and 2 examples per label
  - [ ] Data collection: source, labeling process, label distribution, 3 difficult examples with decisions
  - [ ] Fine-tuning: base model, training setup, at least one hyperparameter decision
  - [ ] Baseline: prompt used and how results were collected
  - [ ] Evaluation report: accuracy + per-class metrics for both models, confusion matrix as markdown table, 3 wrong predictions analyzed, sample-classifications table (3–5 posts with label + confidence, ≥1 correct example explained)
  - [ ] Reflection: what the model learned vs. what you intended
  - [ ] Spec reflection: one way the spec helped, one way implementation diverged and why
  - [ ] AI usage: ≥2 specific instances with what you directed, what it produced, what you changed
- [ ] Demo video (3–5 min)

---

## Grading

Full rubric: [course grading page](https://courses.codepath.org/courses/ai201/pages/grading#heading-project-3-takemeter)

---

## Key Reminders

- **Labels are your most important design decision.** Vague labels → vague model. Spend more time here than you think you need to.
- **Balance your dataset.** Aim for at least 20% per label. A model trained on an 80/20 split will predict the majority class almost constantly.
- **Run the baseline honestly.** It tells you whether fine-tuning actually helped.
- **Wrong predictions are your most valuable data.** They reveal what the model actually captured vs. what you intended.
- **If accuracy is suspiciously high (>95% on a subjective task):** check for test set leakage or labels that are too easy.
- **Collect data before labeling.** Read 30–40 examples first — you may need to revise your labels before committing to 200 annotations.
