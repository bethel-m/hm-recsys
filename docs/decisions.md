# Modeling & Data Decisions

- **Top 1% Share (17.74%)**: Strong popularity concentration supports popularity candidates and requires diversity guardrails in Phase 5.
- **Repurchase Rate (12.66%)**: Include historical repurchase candidates alongside new discovery candidates.
- **Purchase Distribution (Median=4.0, P90=30.0)**: Sparse per-user history means cold/low-history users rely heavily on segment popularity and content features.
- **Weekly New Items (1056.2/wk)**: Continuous new item arrivals require text/image embeddings for cold-start ranking.
- **Weekly Seasonality**: Strong temporal shifts justify recent-window features and weekly/rolling model updates.
- **Article Lifespan (mean 143.6d)**: Short-to-medium active windows highlight the value of recent sales velocity and trend features.
- **Age-Band Product Mix**: Segment popularity by demographic/customer segment provides useful prior signal for cold-start customers.
- **Sales Channel Split**: Retain sales channel indicators as features in ranking models.
- **Buyer Segments per Week**: Track metrics broken down by active, lapsed, and new buyers so improvements in one segment do not mask regressions in another.
- **New Article Share**: Non-trivial share of purchases on newly introduced items reinforces content/recency signals.
- **Catalogue Ceiling**: Monitor outside share across weeks; widen window from 4 to 6 or 8 weeks if outside share exceeds ~10–15%.
- **Validation Buyer Counts**: Aggregate metrics across all four validation weeks (-4..-1) to reduce single-week noise.


# Modeling & Data Decisions

- **Top 1% Share (17.74%)**: Strong popularity concentration supports popularity candidates and requires diversity guardrails in Phase 5.
- **Repurchase Rate (12.66%)**: Include historical repurchase candidates alongside new discovery candidates.
- **Purchase Distribution (Median=4.0, P90=30.0)**: Sparse per-user history means cold/low-history users rely heavily on segment popularity and content features.
- **Weekly New Items (1056.2/wk)**: Continuous new item arrivals require text/image embeddings for cold-start ranking.
- **Weekly Seasonality**: Strong temporal shifts justify recent-window features and weekly/rolling model updates.
- **Article Lifespan (mean 143.6d)**: Short-to-medium active windows highlight the value of recent sales velocity and trend features.
- **Age-Band Product Mix**: Segment popularity by demographic/customer segment provides useful prior signal for cold-start customers.
- **Sales Channel Split**: Retain sales channel indicators as features in ranking models.
- **Buyer Segments per Week**: Track metrics broken down by active, lapsed, and new buyers so improvements in one segment do not mask regressions in another.
- **New Article Share**: Non-trivial share of purchases on newly introduced items reinforces content/recency signals.
- **Catalogue Ceiling**: Monitor outside share across weeks; widen window from 4 to 6 or 8 weeks if outside share exceeds ~10–15%.
- **Validation Buyer Counts**: Aggregate metrics across all four validation weeks (-4..-1) to reduce single-week noise.
- **Validation Buyer Counts**: Aggregate metrics across all four validation weeks (-4..-1) to reduce single-week noise.
# injest Decision Log

- **article_id**: Cast to INTEGER across all tables.
- **price**: Cast to FLOAT (scaled currency).
- **Transactions Collapse**: Identical transactions on the same day for the same customer/article/price/channel were collapsed into a `quantity` column, merging {merged_rows} rows.
# injest Decision Log

- **article_id**: Cast to INTEGER across all tables.
- **price**: Cast to FLOAT (scaled currency).
- **Transactions Collapse**: Identical transactions on the same day for the same customer/article/price/channel were collapsed into a `quantity` column, merging {merged_rows} rows.

## Step 1.8: Recommendable Catalogue Decision
- **Catalogue Window**: 4-week sales window resulted in an acceptable average outside share of 4.70%.
# injest Decision Log

- **article_id**: Cast to INTEGER across all tables.
- **price**: Cast to FLOAT (scaled currency).
- **Transactions Collapse**: Identical transactions on the same day for the same customer/article/price/channel were collapsed into a `quantity` column, merging {merged_rows} rows.

## Step 1.8: Recommendable Catalogue Decision
- **Catalogue Window**: 4-week sales window resulted in an acceptable average outside share of 4.66%.
# injest Decision Log

- **article_id**: Cast to INTEGER across all tables.
- **price**: Cast to FLOAT (scaled currency).
- **Transactions Collapse**: Identical transactions on the same day for the same customer/article/price/channel were collapsed into a `quantity` column, merging {merged_rows} rows.

## Step 1.8: Recommendable Catalogue Decision
- **Catalogue Window**: 4-week sales window resulted in an acceptable average outside share of 4.80%.
