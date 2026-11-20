# here its to convert the data to the parquet form form its original csv format
import duckdb
import polars as pl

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
  COPY (SELECT t.t_dat, m.cust_idx,t.customer_id, t.article_id, t.price, t.channel
        FROM tx t JOIN cust_map m USING (customer_id))
  TO 'data/processed/transactions.parquet' (FORMAT PARQUET)
""")


# Eagerly load the parquet file into a Polars DataFrame
df = pl.read_parquet("data/processed/transactions.parquet")

# View the first 10 rows
print(df.head(10))
