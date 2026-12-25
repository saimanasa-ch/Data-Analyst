# NLP Review Sentiment & Aspect Mining

**Business question:** What exactly are unhappy customers complaining about,
and can simple NLP triage negative reviews reliably?

> Portfolio project using reproducible synthetic reviews (12,000 rows).
> It demonstrates method; it is not real company data.

## Headline findings

- Lexicon sentiment classifier vs low-rating (1-2 star) label:
  **accuracy 86%**, precision 0.49, recall 0.77, F1 0.60.
- Worst aspect: **support** — 43% of its
  mentions are negative.
- Aspect summary and top negative terms (document-frequency lift) are in
  `reports/aspect_summary.csv` and `reports/top_negative_terms.csv`.

![Aspect negative rate](reports/charts/aspect_negative_rate.svg)

## Method

1. Aspect extraction for delivery, quality, price, support, and packaging.
2. Transparent lexicon sentiment scoring — every prediction is explainable.
3. Honest evaluation against rating-derived labels: precision, recall, F1,
   not just accuracy.
4. Term-lift analysis to surface the words most associated with low ratings.

## Recommendation

Fix the worst aspect first, route predicted-negative reviews to support
within 24 hours, and only move to an ML/LLM classifier once the lexicon
baseline and its error rate are documented.

## Limitations

Synthetic template reviews are easier than real text (sarcasm, mixed
sentiment, misspellings); rating-derived labels are a proxy for sentiment.
