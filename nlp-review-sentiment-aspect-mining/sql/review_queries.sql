-- Aspect mining with text search (portable LIKE version)
SELECT
  CASE WHEN LOWER(review_text) LIKE '%delivery%' OR LOWER(review_text) LIKE '%shipping%' THEN 'delivery'
       WHEN LOWER(review_text) LIKE '%support%' OR LOWER(review_text) LIKE '%returns%' THEN 'support'
       WHEN LOWER(review_text) LIKE '%price%' OR LOWER(review_text) LIKE '%expensive%' THEN 'price'
       ELSE 'other' END AS aspect,
  COUNT(*) AS reviews, AVG(rating) AS avg_rating,
  AVG(CASE WHEN rating <= 2 THEN 1.0 ELSE 0 END) AS low_rating_rate
FROM reviews GROUP BY aspect ORDER BY low_rating_rate DESC;
