# TakeMeter Demo Script (~2.5–3 min)

## 1. Intro (20s)
"This is TakeMeter — a fine-tuned DistilBERT classifier for r/cscareerquestions. Instead of
sorting posts by topic, it classifies *rhetorical mode*: is the poster venting, asking for
advice, or making an argument / sharing an experience? Same topics — layoffs, offers, AI
anxiety — but very different posts, and that's the axis the community actually responds
along."

## 2. Show the labels (15s)
"Three labels: `venting` — emotion or solidarity, no real ask. `advice_seeking` — a genuine,
concrete question that's the post's main point. `commentary` — a defended opinion or a
recounted story/event, without an ask."

## 3. Live classifications — 5 posts with label + confidence (60–70s)
Run these through the fine-tuned model and show label + confidence on screen for each:

1. "New grad: Take $100k for 50hr/week job or wait for better offer? Worth risking my mental
   health?" → predicted `advice_seeking`, confidence 0.99.
2. "Is anyone else seeing fewer junior engineers around?…" → predicted `advice_seeking`,
   confidence 0.96.
3. "Agent coding boring. Been using agents and now my work feels so boring…" → predicted
   `advice_seeking`, confidence 0.98.
4. "A Mid-Level Developer's experience talking with the CTO of an AI-First Company…" →
   predicted `advice_seeking`, confidence 0.94.
5. "Honestly, F*** LINKEDIN! Why do we still put up with it!?…" → predicted `commentary`,
   confidence 0.51.

**Narrate the correct one:** "The $100k-vs-wait post is correct — it's an explicit two-option
decision with no rhetorical hedging and no competing story riding on top of it. The ask
*is* the whole post, so the model nails it with 0.99 confidence."

**Narrate the incorrect one:** "The 'fewer junior engineers' post is wrong — true label is
`venting`, but the model predicted `advice_seeking` at 0.96 confidence. This is a classic
rhetorical 'anyone else?' framing — it's seeking solidarity, not actually asking a question
it wants answered. The model latched onto the surface question mark instead of judging
whether the ask was genuine."

## 4. Evaluation walkthrough (45–50s)
"On the same 30-post test set, the zero-shot Groq baseline got 0.833 accuracy / 0.707
macro-F1. The fine-tuned DistilBERT got 0.700 accuracy / 0.570 macro-F1 — so fine-tuning
actually underperformed the baseline here, missing our success bar of beating it by 0.10.

The confusion matrix shows why: 6 of 7 minority-class errors — `venting` and `commentary`
posts — got misclassified as `advice_seeking`. The model learned a shallow proxy: 'this is
phrased as a question, so it must be advice_seeking,' instead of the actual rule, which is
whether the question is the post's genuine primary point. With only ~85 advice_seeking
training examples, it never saw enough contrastive rhetorical-question examples to unlearn
that shortcut.

This is a real negative result, not a bug — I traced and fixed two actual training bugs
first (a warmup schedule that never finished ramping, and accuracy-based checkpoint
selection that rewarded majority-class collapse), and the gap held up after both fixes."

## 5. Close (10s)
"So the model captured 'question mark → advice-seeking' instead of the rhetorical-vs-genuine
distinction I intended — a good illustration of the gap between what you specify and what a
small fine-tune actually learns."
