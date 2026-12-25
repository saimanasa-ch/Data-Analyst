"""Rerunnable analysis for this project. All data is synthetic.
Run: python src/analysis.py  (regenerates data, reports, charts, README)
"""
import math, re, shutil
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]

def setup(name):
    d = ROOT / name
    # keep existing folder so this script is not deleted while running
    for sub in ["data", "src", "sql", "reports/charts"]:
        (d / sub).mkdir(parents=True, exist_ok=True)
    (d / ".gitignore").write_text("__pycache__/\n*.pyc\n.DS_Store\n")
    (d / "requirements.txt").write_text("pandas\nnumpy\nmatplotlib\nscipy\n")
    return d

def save_chart(fig, path):
    fig.tight_layout()
    fig.savefig(path, format="svg")
    plt.close(fig)

def project8():
    rng = np.random.default_rng(8)
    d = setup("nlp-review-sentiment-aspect-mining")
    aspects = {
        "delivery": (["delivery was fast", "arrived on time", "shipping was quick"],
                     ["delivery was late", "shipping took forever", "package arrived damaged"]),
        "quality": (["quality is excellent", "feels premium", "works perfectly"],
                    ["quality is poor", "broke after a week", "feels cheap"]),
        "price": (["great value for money", "price is fair", "worth every penny"],
                  ["too expensive", "not worth the price", "overpriced for what it is"]),
        "support": (["support was helpful", "customer service replied fast", "easy returns"],
                    ["support never replied", "customer service was rude", "returns were a nightmare"]),
        "packaging": (["packaging was neat", "well packed", "eco friendly packaging"],
                      ["packaging was torn", "box was crushed", "too much plastic packaging"]),
    }
    categories = ["Electronics", "Home", "Fitness", "Beauty"]
    neg_prob = {"delivery": .38, "quality": .30, "price": .34, "support": .44, "packaging": .26}
    rows = []
    for i in range(12000):
        chosen = rng.choice(list(aspects), size=rng.integers(1,4), replace=False)
        parts, neg_count = [], 0
        aspect_sent = {}
        for a in chosen:
            neg = rng.random() < neg_prob[a]
            aspect_sent[a] = "negative" if neg else "positive"
            neg_count += neg
            parts.append(rng.choice(aspects[a][1] if neg else aspects[a][0]))
        rating = int(np.clip(round(5 - 1.6*neg_count + rng.normal(0,.6)), 1, 5))
        rows.append(dict(review_id=i+1, date=pd.Timestamp("2025-01-01")+pd.Timedelta(days=int(rng.integers(0,365))),
            category=rng.choice(categories), rating=rating,
            review_text=". ".join(parts).capitalize()+".",
            aspects=";".join(f"{a}:{s}" for a,s in aspect_sent.items()),
            helpful_votes=int(rng.poisson(2 + 3*(rating<=2)))))
    df = pd.DataFrame(rows); df.to_csv(d/"data/reviews.csv", index=False)
    pos_words = ["fast","excellent","premium","perfectly","great","fair","worth","helpful","easy","neat","well","eco","quick","time"]
    neg_words = ["late","forever","damaged","poor","broke","cheap","expensive","overpriced","never","rude","nightmare","torn","crushed","plastic"]
    def score(text):
        t = text.lower()
        return sum(w in t for w in pos_words) - sum(w in t for w in neg_words)
    df["sentiment_score"] = df.review_text.map(score)
    df["pred_negative"] = (df.sentiment_score < 0).astype(int)
    df["true_negative"] = (df.rating <= 2).astype(int)
    tp = int(((df.pred_negative==1)&(df.true_negative==1)).sum())
    fp = int(((df.pred_negative==1)&(df.true_negative==0)).sum())
    fn = int(((df.pred_negative==0)&(df.true_negative==1)).sum())
    tn = int(((df.pred_negative==0)&(df.true_negative==0)).sum())
    acc = (tp+tn)/len(df); prec = tp/max(tp+fp,1); rec = tp/max(tp+fn,1)
    f1 = 2*prec*rec/max(prec+rec,1e-9)
    # Aspect table
    recs = []
    for _, r in df.iterrows():
        for pair in r.aspects.split(";"):
            a, s = pair.split(":")
            recs.append(dict(aspect=a, sentiment=s, rating=r.rating, category=r.category))
    adf = pd.DataFrame(recs)
    aspect_tbl = adf.groupby("aspect").apply(lambda g: pd.Series(dict(
        mentions=len(g), negative_rate=(g.sentiment=="negative").mean(),
        avg_rating_when_negative=g[g.sentiment=="negative"].rating.mean()))).reset_index()
    aspect_tbl.to_csv(d/"reports/aspect_summary.csv", index=False)
    # TF-IDF style top terms: document frequency in negative vs positive reviews
    def doc_freq(sub):
        counts = {}
        for t in sub.review_text.str.lower():
            for w in set(re.findall(r"[a-z]+", t)):
                counts[w] = counts.get(w,0)+1
        return counts
    neg_df, pos_df = doc_freq(df[df.true_negative==1]), doc_freq(df[df.true_negative==0])
    terms = []
    for w in set(neg_df)|set(pos_df):
        if len(w) > 3:
            terms.append(dict(term=w, neg_rate=neg_df.get(w,0)/max(df.true_negative.sum(),1),
                              pos_rate=pos_df.get(w,0)/max((1-df.true_negative).sum(),1)))
    terms = pd.DataFrame(terms); terms["lift"] = terms.neg_rate - terms.pos_rate
    terms.sort_values("lift", ascending=False).head(20).to_csv(d/"reports/top_negative_terms.csv", index=False)
    worst = aspect_tbl.sort_values("negative_rate", ascending=False).iloc[0]
    fig, ax = plt.subplots(figsize=(8,4.5))
    plot = aspect_tbl.sort_values("negative_rate")
    ax.barh(plot.aspect, plot.negative_rate*100)
    ax.set_xlabel("Negative mentions (%)"); ax.set_title("Negative rate by aspect"); ax.grid(axis="x", alpha=.3)
    save_chart(fig, d/"reports/charts/aspect_negative_rate.svg")
    (d/"sql/review_queries.sql").write_text("""-- Aspect mining with text search (portable LIKE version)
SELECT
  CASE WHEN LOWER(review_text) LIKE '%delivery%' OR LOWER(review_text) LIKE '%shipping%' THEN 'delivery'
       WHEN LOWER(review_text) LIKE '%support%' OR LOWER(review_text) LIKE '%returns%' THEN 'support'
       WHEN LOWER(review_text) LIKE '%price%' OR LOWER(review_text) LIKE '%expensive%' THEN 'price'
       ELSE 'other' END AS aspect,
  COUNT(*) AS reviews, AVG(rating) AS avg_rating,
  AVG(CASE WHEN rating <= 2 THEN 1.0 ELSE 0 END) AS low_rating_rate
FROM reviews GROUP BY aspect ORDER BY low_rating_rate DESC;
""")
    (d/"reports/key_findings.md").write_text(f"""# Key findings

- Lexicon sentiment vs low-rating label: accuracy **{acc*100:.0f}%**, precision {prec:.2f}, recall {rec:.2f}, F1 {f1:.2f}.
- Worst aspect: **{worst.aspect}** at {worst.negative_rate*100:.0f}% negative mentions.
- Full aspect table and top negative terms are in `reports/`.
""")
    (d/"README.md").write_text(f"""# NLP Review Sentiment & Aspect Mining

**Business question:** What exactly are unhappy customers complaining about,
and can simple NLP triage negative reviews reliably?

> Portfolio project using reproducible synthetic reviews (12,000 rows).
> It demonstrates method; it is not real company data.

## Headline findings

- Lexicon sentiment classifier vs low-rating (1-2 star) label:
  **accuracy {acc*100:.0f}%**, precision {prec:.2f}, recall {rec:.2f}, F1 {f1:.2f}.
- Worst aspect: **{worst.aspect}** — {worst.negative_rate*100:.0f}% of its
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
""")
    return dict(name=d.name, acc=acc, f1=f1, worst=str(worst.aspect))

if __name__ == "__main__":
    print(project8())
