# Exploratory Data Analysis (Subset v1)

1. **Top 1% Article Sales Share**: Top 1% of sold articles account for **17.74%** of total sales volume.

2. **Customer Repurchase Rate**: **12.66%** of unique customer-article pairs have >1 unit purchased.

3. **Purchases per Customer**: Median = **4.0**, P90 = **30.0** transaction rows across subset customers.

4. **New Articles First Sold Weekly**: Average of **1056.2** articles debut per week.

5. **Weekly Sales Over Time**: Weekly volume ranges from **38,828** to **120,787** units across the window.

6. **Article Selling Lifespan**: Mean active span is **143.6 days** (median **115.0 days**).

7. **Age Band vs. Product Group**: Purchase distributions vary across age bands and top product groups.

8. **Online vs. Store Split**: Transactions split across sales channels (1 vs. 2), with online accounting for the majority of volume.

9. **Buyer Segment Shares (Val Weeks)**: Week -4 (2020-08-19): active=74.8%, lapsed=16.1%, new=9.2%; Week -3 (2020-08-26): active=73.2%, lapsed=16.9%, new=9.8%; Week -2 (2020-09-02): active=72.8%, lapsed=17.1%, new=10.1%; Week -1 (2020-09-09): active=72.7%, lapsed=17.3%, new=10.0%

10. **New Article Purchase Share**: Week -4: 20.33%; Week -3: 24.77%; Week -2: 22.94%; Week -1: 24.17%; Week 0: 24.99%

11. **Outside Recommendable Catalogue Share**: Week -4: 4.26%; Week -3: 3.23%; Week -2: 5.91%; Week -1: 5.70%; Week 0: 4.56%

12. **Buyers per Validation Week**: Week -4 (2020-08-19): 15,754 buyers; Week -3 (2020-08-26): 17,521 buyers; Week -2 (2020-09-02): 16,555 buyers; Week -1 (2020-09-09): 15,710 buyers


# Exploratory Data Analysis (Subset v1)

1. **Top 1% Article Sales Share**: Top 1% of sold articles account for **17.74%** of total sales volume.

2. **Customer Repurchase Rate**: **12.66%** of unique customer-article pairs have >1 unit purchased.

3. **Purchases per Customer**: Median = **4.0**, P90 = **30.0** transaction rows across subset customers.

4. **New Articles First Sold Weekly**: Average of **1056.2** articles debut per week.

5. **Weekly Sales Over Time**: Weekly volume ranges from **38,828** to **120,787** units across the window.

6. **Article Selling Lifespan**: Mean active span is **143.6 days** (median **115.0 days**).

7. **Age Band vs. Product Group**: Purchase distributions vary across age bands and top product groups.

8. **Online vs. Store Split**: Transactions split across sales channels (1 vs. 2), with online accounting for the majority of volume.

9. **Buyer Segment Shares (Val Weeks)**: Week -4 (2020-08-19): active=74.8%, lapsed=16.1%, new=9.2%; Week -3 (2020-08-26): active=73.2%, lapsed=16.9%, new=9.8%; Week -2 (2020-09-02): active=72.8%, lapsed=17.1%, new=10.1%; Week -1 (2020-09-09): active=72.7%, lapsed=17.3%, new=10.0%

10. **New Article Purchase Share**: Week -4: 20.33%; Week -3: 24.77%; Week -2: 22.94%; Week -1: 24.17%; Week 0: 24.99%

11. **Outside Recommendable Catalogue Share**: Week -4: 4.26%; Week -3: 3.23%; Week -2: 5.91%; Week -1: 5.70%; Week 0: 4.56%

12. **Buyers per Validation Week**: Week -4 (2020-08-19): 15,754 buyers; Week -3 (2020-08-26): 17,521 buyers; Week -2 (2020-09-02): 16,555 buyers; Week -1 (2020-09-09): 15,710 buyers

12. **Buyers per Validation Week**: Week -4 (2020-08-19): 15,754 buyers; Week -3 (2020-08-26): 17,521 buyers; Week -2 (2020-09-02): 16,555 buyers; Week -1 (2020-09-09): 15,710 buyers


# Injest EDA Notes

- Raw transaction rows: 31788324
- Collapsed transaction rows: 28813419
- Merged duplicate/repeat transaction rows: 2974905


# Injest EDA Notes

- Raw transaction rows: 31788324
- Collapsed transaction rows: 28813419
- Merged duplicate/repeat transaction rows: 2974905

## Validation & Soft Check Report
- Customers with missing/null age: 15,861 / 1,371,980
- Cold-start customers (zero purchases): 9,699 / 1,371,980
- Articles detail_desc fallback plan: Using prod_name + product_type_name + colour_group_name + section_name if detail_desc is missing.

## Recommendable Catalogue Outside-Share Analysis

- **Week -4 (Cutoff 2020-08-19)**: Outside share = `4.56%`
- **Week -3 (Cutoff 2020-08-26)**: Outside share = `3.33%`
- **Week -2 (Cutoff 2020-09-02)**: Outside share = `5.60%`
- **Week -1 (Cutoff 2020-09-09)**: Outside share = `5.71%`
- **Week 0 (Cutoff 2020-09-16)**: Outside share = `4.30%`


# Injest EDA Notes

- Raw transaction rows: 31788324
- Collapsed transaction rows: 28813419
- Merged duplicate/repeat transaction rows: 2974905

## Validation & Soft Check Report
- Customers with missing/null age: 15,861 / 1,371,980
- Cold-start customers (zero purchases): 9,699 / 1,371,980
- Articles detail_desc fallback plan: Using prod_name + product_type_name + colour_group_name + section_name if detail_desc is missing.

## Recommendable Catalogue Outside-Share Analysis

- **Week -4 (Cutoff 2020-08-19)**: Outside share = `4.37%`
- **Week -3 (Cutoff 2020-08-26)**: Outside share = `3.26%`
- **Week -2 (Cutoff 2020-09-02)**: Outside share = `5.74%`
- **Week -1 (Cutoff 2020-09-09)**: Outside share = `5.66%`
- **Week 0 (Cutoff 2020-09-16)**: Outside share = `4.26%`


# Injest EDA Notes

- Raw transaction rows: 31788324
- Collapsed transaction rows: 28813419
- Merged duplicate/repeat transaction rows: 2974905

## Validation & Soft Check Report
- Customers with missing/null age: 15,861 / 1,371,980
- Cold-start customers (zero purchases): 9,699 / 1,371,980
- Articles detail_desc fallback plan: Using prod_name + product_type_name + colour_group_name + section_name if detail_desc is missing.

## Recommendable Catalogue Outside-Share Analysis

- **Week -4 (Cutoff 2020-08-19)**: Outside share = `4.55%`
- **Week -3 (Cutoff 2020-08-26)**: Outside share = `3.22%`
- **Week -2 (Cutoff 2020-09-02)**: Outside share = `6.15%`
- **Week -1 (Cutoff 2020-09-09)**: Outside share = `5.72%`
- **Week 0 (Cutoff 2020-09-16)**: Outside share = `4.37%`
