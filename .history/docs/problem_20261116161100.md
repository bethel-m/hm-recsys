# Problem Definition: Personalised Product Recommendations

> Status: v1 — written before any modelling. Changes to this file are recorded in `docs/decisions.md`.

## 1. Context

A fashion retailer sells ~105k products to ~1.37M customers through stores and online. Customers see a small number of product slots on the homepage and on product pages. Today those slots are filled with best-sellers, so every customer sees roughly the same items.

This project builds the recommendation service that fills those slots with items each customer is likely to buy, using the public H&M Personalized Fashion Recommendations dataset as the retailer's historical data.

## 2. Surfaces

| Surface | Input | Output | Primary use |
|---|---|---|---|
| **Homepage — "For you"** | `customer_id` | 12 ranked articles | Personalised discovery and repeat purchase |
| **Product page — "Similar items"** | `article_id` | 12 ranked articles | Alternatives and complements while browsing |

The homepage surface is the main focus. "Similar items" is a secondary surface that reuses the item-similarity components.

## 3. Prediction task

**Homepage.** At the start of week *W* (cutoff time *T*), using only data from before *T*, predict for each customer a ranked list of 12 articles they will purchase during the 7 days `[T, T+7d)`.

- Recommendations are computed in a **daily/weekly batch** and served from a cache, with online re-ranking at request time.
- A "purchase" is any row in `transactions_train` for that customer and article in the target week, through any sales channel.
- Repeat purchases count: recommending an item the customer bought before is allowed if they buy it again.

**Similar items.** Given article *A* and cutoff *T*, rank 12 articles that customers who bought *A* before *T* are likely to buy within the following 7 days. Ground truth: co-purchases in the target week by customers who bought *A* in the 4 weeks before *T*.

**Week definition.** Weeks run Wednesday to Tuesday, aligned to the last date in the dataset (2020-09-22, a Tuesday). `week_id = 0` is the final week; earlier weeks count down (−1, −2, …).

## 4. Users and items we must serve

Segments are defined **as of the cutoff *T***, using history before *T* only.

### Customer segments
| Segment | Definition | Why it matters |
|---|---|---|
| **Active** | ≥ 1 purchase in the 12 weeks before *T* | Rich recent history; most personalisation value |
| **Lapsed** | Purchases exist, but none in the 12 weeks before *T* | Stale history; tastes and season may have changed |
| **New (cold start)** | No purchases before *T* | Only profile data (age, club status) is available |

### Item segments
| Segment | Definition |
|---|---|
| **New item** | First sale within the 2 weeks before *T*, or no sales yet |
| **Established item** | First sale more than 2 weeks before *T* |

### Recommendable catalogue
The dataset has no stock data. As a proxy, an article is **recommendable at *T*** if it sold at least once in the 4 weeks before *T*. Recommending anything else is a guardrail violation.

## 5. Success metrics

### Primary (offline)
- **MAP@12** on the evaluation weeks, over customers who purchased at least once in the target week. This matches the original competition metric, so results are comparable to public references.

### Secondary (offline)
- **Recall@12** and **NDCG@12** on the same population.
- **Candidate recall@K** (K = 50, 100, 200) for the candidate-generation stage: the share of target-week purchases that appear anywhere in the candidate set. This is the ceiling for the ranker.
- All metrics **broken down by customer segment and item segment**.

### Beyond accuracy (reported alongside every model)
- **Catalogue coverage:** % of recommendable articles that appear in at least one customer's top 12.
- **Intra-list diversity:** average number of distinct `product_group_name` values in a top-12 list.
- **Popularity concentration:** % of recommended slots taken by the 100 best-selling articles of the previous week.
- **New-item exposure:** % of slots filled by new items.

### Simulated online (clearly labelled as simulated)
- Click-through rate and conversion from a simulated A/B test with a user simulator (Phase 7). These numbers show the methodology, not real-world impact.

## 6. Guardrails

A model that improves MAP@12 but breaks a guardrail is not promoted.

| Guardrail | Threshold |
|---|---|
| p95 latency, `GET /recommendations` | < 100 ms at 50 requests/second on the development laptop |
| p95 latency, `GET /similar` | < 50 ms at 50 requests/second |
| Recommendable catalogue only | 0 non-recommendable articles served |
| Category concentration | No more than 4 of the 12 slots from the same `product_group_name` |
| Catalogue coverage | Not lower than the best popularity baseline |
| Segment regression | No customer segment's MAP@12 drops more than 5% (relative) versus the current production model |
| Availability | Every request gets a response: the popularity fallback serves if any dependency fails |

## 7. Baselines

Every model is compared with these, on the same weeks:

1. **Global popularity** — top 12 articles sold in the week before *T*.
2. **Segment popularity** — top 12 per age band in the week before *T*.
3. **Buy again** — the customer's most recent purchases, filled up with global popularity.
4. **Buy again + segment popularity** — the strongest expected simple baseline.

**Target:** the final model beats the strongest baseline on MAP@12 by more than the week-to-week standard deviation of that baseline across the validation weeks, without breaking any guardrail. A gain smaller than normal week-to-week noise is not counted as an improvement.

## 8. Evaluation protocol

- **Test week:** `week_id = 0` (2020-09-16 to 2020-09-22). Used **once**, for the final reported numbers.
- **Validation weeks:** `week_id = −4 … −1` (2020-08-19 to 2020-09-15). A rolling backtest: for each week, train on data before it and evaluate on it. Report the mean and standard deviation across the four weeks.
- **Training data:** all weeks before the validation week being evaluated, within the data window.
- Model selection, threshold choices and feature decisions use validation weeks only.
- Every experiment is logged to MLflow with the data version, code commit and evaluation weeks.

## 9. Data available at decision time

| Source | Available? | Notes |
|---|---|---|
| Transactions before *T* | Yes | Date only, no time of day |
| Customer profile | Yes | Age (some missing), club status, fashion-news preference, hashed postal code |
| Article metadata | Yes | Product type, group, colour, department, section, text description (some missing) |
| Product images | Not in v1 | Out of scope (see section 11) |
| Browsing, clicks, impressions | **No** | Not in the dataset; impressions and clicks are only logged by our own system from Phase 6 |
| Stock / availability | **No** | Approximated by recent sales (section 4) |
| Returns | **No** | Purchases are treated as positive signals even though some were returned |

## 10. Constraints

- **Hardware:** one Intel MacBook, 32 GB RAM, CPU only. Optional GPU jobs (text embeddings, two-tower model) may run on Kaggle or Colab, with outputs saved as files.
- **Data:** public H&M dataset only. Modelling uses a reproducible subset (see `data/processed/<version>/manifest.json`).
- **Reproducibility:** `make data`, `make train`, `make eval` and `make demo` rebuild everything from the raw files.
- **Cost:** €0 infrastructure, except an optional free-tier host for the public demo.

## 11. Out of scope (v1)

- Image-based models.
- Real-time streaming features (Kafka, Flink); features are batch-computed.
- Session-based recommendations (the dataset has no sessions).
- Price optimisation, promotions, or business-margin weighting.
- Real user traffic; all online results are simulated.

## 12. Known limitations and risks

| Limitation | Effect | Mitigation |
|---|---|---|
| Offline data was not generated by our recommender | Offline metrics can favour items that were already popular | Report popularity concentration; simulated A/B test in Phase 7 |
| No impressions in the historical data | Cannot separate "not shown" from "not wanted" | Treat all non-purchased items as unlabelled, not as negatives, when interpreting results |
| Strong popularity effect | Models can collapse onto best-sellers | Diversity and coverage guardrails; re-ranking in Phase 5 |
| Seasonality | A model trained in one season degrades in the next | Rolling backtest; weekly retraining with promotion gates |
| Price is scaled, not real currency | No revenue-based metrics | Report purchase-count metrics only |
| Many customers are cold start | Personalisation helps fewer customers than it seems | Report metrics by segment; dedicated cold-start path |

## 13. Definition of done

- [ ] All four baselines and the final two-stage model evaluated on the same validation weeks and the test week.
- [ ] Results reported with mean ± standard deviation across validation weeks, broken down by segment.
- [ ] Every guardrail in section 6 measured and met, or the failure explained.
- [ ] Service running with documented latency under load.
- [ ] Weekly retraining with an automated promotion gate and a tested rollback.
- [ ] Case study in `docs/case-study.md` explaining the main trade-offs and failures.
