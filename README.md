# ScamShield

SMS, URL and WhatsApp scam triage for India-style messages.
Built for the Nexora AI Lab screening (Problem B4).

## Status
Work in progress.

## Planned sections
- Problem and approach
- How to run (3 commands)
- Results table (baselines vs model)
- The trap and how I handled it
- What failed
- Limitations
- AI use disclosure (see AI_USE.md)
## Progress log
- Day 1: SMS data deduplicated: 5,572 rows before, 5,157 after (415 duplicates removed, 0 label conflicts).
  Split 70/15/15 after deduplication.
  Baselines on test set (774 messages):
  | Model | PR-AUC | FPR @ 95% recall |
  |---|---|---|
  | Keyword rules | 0.843 | 0.071 |
  | Naive Bayes (word TF-IDF) | 0.936 | 0.128 |