# here its to convert the data to the parquet form form its original csv format
import duckdb

# the transaction data
con = duckdb.connect()
con.execute("""
  CREATE TABLE tx AS
  SELECT CAST(t_dat AS DATE) AS t_dat,
         customer_id,
         CAST(article_id AS INTEGER) AS article_id,
         CAST(price AS FLOAT) AS price,
         CAST(sales_channel_id AS TINYINT) AS channel
  FROM read_csv_auto('data/raw/transactions_train.csv')
""")
con.execute("""
  CREATE TABLE cust_map AS
  SELECT customer_id, ROW_NUMBER() OVER (ORDER BY customer_id) - 1 AS cust_idx
  FROM (SELECT DISTINCT customer_id FROM tx)
""")
we = con.execute("""
  COPY (SELECT t.t_dat, m.cust_idx,t.article_id, t.price, t.channel
        FROM tx t JOIN cust_map m USING (customer_id))
  TO 'data/processed/transactions.parquet' (FORMAT PARQUET)
""")


# customer data
con = duckdb.connect()
con.execute("""
  CREATE TABLE cus AS
  SELECT 
         customer_id,
         CAST(FN AS TINYINT) AS FN,
         CAST(Active AS TINYINT) AS Active,
         club_member_status,
         fashion_news_frequency,
         age,
         postal_code,
  FROM read_csv_auto('data/raw/transactions_train.csv')
""")
# con.execute("""
#   CREATE TABLE cust_map AS
#   SELECT customer_id, ROW_NUMBER() OVER (ORDER BY customer_id) - 1 AS cust_idx
#   FROM (SELECT DISTINCT customer_id FROM tx)
# """)
we = con.execute("""
  COPY (SELECT c.customer_id, m.cust_idx,c.FN, c.Active, c.club_member_status,c.age,c.postal_code
        FROM cus c JOIN cust_map m USING (customer_id))
  TO 'data/processed/customers.parquet' (FORMAT PARQUET)
""")
