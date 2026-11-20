import duckdb

con = duckdb.connect()

# Load Articles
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

# Load Customers
# con.execute("""
#   CREATE TABLE cus AS
#   SELECT
#          customer_id,
#          CAST(FN AS TINYINT) AS FN,
#          CAST(Active AS TINYINT) AS Active,
#          club_member_status,
#          fashion_news_frequency,
#          age,
#          postal_code
#   FROM read_csv_auto('data/raw/customers.csv')
# """)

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
# Load Raw Transactions
con.execute("""
  CREATE TABLE tx_raw AS
  SELECT CAST(t_dat AS DATE) AS t_dat,
         customer_id,
         CAST(article_id AS INTEGER) AS article_id,
         CAST(price AS FLOAT) AS price,
         CAST(sales_channel_id AS TINYINT) AS channel
  FROM read_csv_auto('data/raw/transactions_train.csv')
""")

#  Enforce Referential Integrity:
# Keep only transactions where BOTH the customer and article exist in their respective master tables.
con.execute("""
  CREATE TABLE tx AS
  SELECT t.t_dat, t.customer_id, t.article_id, t.price, t.channel
  FROM tx_raw t
  INNER JOIN cus c ON t.customer_id = c.customer_id
  INNER JOIN art a ON t.article_id = a.article_id
""")

# Create Customer Mapping Index
con.execute("""
  CREATE TABLE cust_map AS
  SELECT customer_id, ROW_NUMBER() OVER (ORDER BY customer_id) - 1 AS cust_idx
  FROM (SELECT DISTINCT customer_id FROM cus)
""")

# Export Parquet Files to data/processed/full/
con.execute("""
  COPY (SELECT t.t_dat, m.cust_idx, t.article_id, t.price, t.channel
        FROM tx t JOIN cust_map m USING (customer_id))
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
print("done---")
