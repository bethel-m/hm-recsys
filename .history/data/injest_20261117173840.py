import os

import duckdb

con = duckdb.connect()

# Ensure output and doc directories exist
os.makedirs("data/processed/full", exist_ok=True)
os.makedirs("docs", exist_ok=True)

# 1. Load Articles
con.execute("""
  CREATE TABLE art AS
  SELECT 
         CAST(article_id AS INTEGER) AS article_id,
         CAST(product_code AS INTEGER) AS product_code,
         prod_name,
         CAST(product_type_no AS INTEGER) AS product_type_no,
         product_type_name,
         product_group_name,
         CAST(graphical_appearance_no AS INTEGER) AS graphical_appearance_no,
         graphical_appearance_name,
         CAST(colour_group_code AS TINYINT) AS colour_group_code,
         colour_group_name
  FROM read_csv_auto('data/raw/articles.csv')
""")

# 2. Load Customers (with age cleaning)
con.execute("""
  CREATE TABLE cus AS
  SELECT 
         customer_id,
         CAST(FN AS TINYINT) AS FN,
         CAST(Active AS TINYINT) AS Active,
         club_member_status,
         fashion_news_frequency,
         CAST(
           CASE WHEN age BETWEEN 16 AND 100 THEN age ELSE NULL END 
           AS INTEGER
         ) AS age,
         postal_code
  FROM read_csv_auto('data/raw/customers.csv')
""")

# 3. Load Raw Transactions
con.execute("""
  CREATE TABLE tx_raw AS
  SELECT CAST(t_dat AS DATE) AS t_dat,
         customer_id,
         CAST(article_id AS INTEGER) AS article_id,
         CAST(price AS FLOAT) AS price,
         CAST(sales_channel_id AS TINYINT) AS sales_channel_id
  FROM read_csv_auto('data/raw/transactions_train.csv')
""")

# 4. Enforce Referential Integrity & Map Customer ID to cust_idx
con.execute("""
  CREATE TABLE cust_map AS
  SELECT customer_id, ROW_NUMBER() OVER (ORDER BY customer_id) - 1 AS cust_idx
  FROM (SELECT DISTINCT customer_id FROM cus)
""")

# Count raw rows before filtering/collapsing
raw_count = con.execute("SELECT COUNT(*) FROM tx_raw").fetchone()[0]

# 5. Collapse identical rows and replace customer_id with cust_idx
con.execute("""
  CREATE TABLE tx_collapsed AS
  SELECT 
         t.t_dat,
         m.cust_idx,
         t.article_id,
         t.price,
         t.sales_channel_id,
         CAST(COUNT(*) AS INTEGER) AS quantity
  FROM tx_raw t
  INNER JOIN cust_map m ON t.customer_id = m.customer_id
  INNER JOIN art a ON t.article_id = a.article_id
  GROUP BY t.t_dat, m.cust_idx, t.article_id, t.price, t.sales_channel_id
""")

collapsed_count = con.execute("SELECT COUNT(*) FROM tx_collapsed").fetchone()[0]
merged_rows = raw_count - collapsed_count

print(f"Original transaction rows: {raw_count}")
print(f"Collapsed transaction rows: {collapsed_count}")
print(f"Rows merged (identical repeat units): {merged_rows}")

# Log metrics to documentation files
with open("docs/eda.md", "w") as f:
    f.write(
        f"# EDA Notes\n\n- Raw transaction rows: {raw_count}\n- Collapsed transaction rows: {collapsed_count}\n- Merged duplicate/repeat transaction rows: {merged_rows}\n"
    )
# Log metrics to documentation files
with open("docs/eda.md", "a") as f:
    f.write(
        f"\n\n# Injest EDA Notes\n\n"
        f"- Raw transaction rows: {raw_count}\n"
        f"- Collapsed transaction rows: {collapsed_count}\n"
        f"- Merged duplicate/repeat transaction rows: {merged_rows}\n"
    )


with open("docs/decisions.md", "w") as f:
    f.write(
        "# Decision Log\n\n- **article_id**: Cast to INTEGER across all tables.\n- **price**: Cast to FLOAT (scaled currency).\n- **Transactions Collapse**: Identical transactions on the same day for the same customer/article/price/channel were collapsed into a `quantity` column, merging {merged_rows} rows.\n"
    )

# 6. Export Parquet Files to data/processed/full/
con.execute("""
  COPY (SELECT t_dat, cust_idx, article_id, price, sales_channel_id, quantity FROM tx_collapsed)
  TO 'data/processed/full/transactions.parquet' (FORMAT PARQUET)
""")

con.execute("""
  COPY (SELECT m.cust_idx, c.FN, c.Active, c.club_member_status, c.fashion_news_frequency, c.age, c.postal_code
        FROM cus c JOIN cust_map m USING (customer_id))
  TO 'data/processed/full/customers.parquet' (FORMAT PARQUET)
""")

con.execute("""
  COPY (SELECT * FROM art)
  TO 'data/processed/full/articles.parquet' (FORMAT PARQUET)
""")

con.execute("""
  COPY (SELECT * FROM cust_map)
  TO 'data/processed/full/customer_map.parquet' (FORMAT PARQUET)
""")

print("Processing complete! All parquet files saved successfully.")
