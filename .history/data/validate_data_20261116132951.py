from datetime import date
from pathlib import Path

import pandera.polars as pa
import polars as pl

# Resolves to ~/base/projects/hm-recsys/data/processed
DATA_DIR = Path(__file__).resolve().parent / "processed"

articles_df = pl.read_parquet(DATA_DIR / "articles.parquet")
customers_df = pl.read_parquet(DATA_DIR / "customers.parquet")
transactions_df = pl.read_parquet(DATA_DIR / "transactions.parquet")

# articles_df = pl.read_parquet("data/processed/articles.parquet")
# customers_df = pl.read_parquet("data/processed/customers.parquet")
# transactions_df = pl.read_parquet("data/processed/transactions.parquet")


# 1. Transaction Schema
class TransactionSchema(pa.DataFrameModel):
    t_dat: date = pa.Field(
        nullable=False, in_range=(date(2018, 9, 20), date(2020, 9, 22))
    )
    cust_idx: int = pa.Field(ge=0)
    article_id: int = pa.Field(nullable=False)
    price: float = pa.Field(ge=0)
    channel: int = pa.Field(isin=[1, 2])

    class Config:
        coerce = True


# 2. Customer Schema
class CustomerSchema(pa.DataFrameModel):
    customer_id: str = pa.Field(nullable=False)
    cust_idx: int = pa.Field(ge=0)
    FN: float = pa.Field(nullable=True)
    Active: float = pa.Field(nullable=True)
    club_member_status: str = pa.Field(nullable=True)
    fashion_news_frequency: str = pa.Field(nullable=True)
    age: int = pa.Field(ge=16, le=100, nullable=True)
    postal_code: str = pa.Field(nullable=False)

    class Config:
        coerce = True


# 3. Article Schema
class ArticleSchema(pa.DataFrameModel):
    article_id: int = pa.Field(ge=0)
    product_code: int = pa.Field(ge=0)
    prod_name: str = pa.Field(nullable=False)
    product_type_no: int = pa.Field(nullable=False)
    product_type_name: str = pa.Field(nullable=False)
    product_group_name: str = pa.Field(nullable=False)
    graphical_appearance_no: int = pa.Field(nullable=False)
    graphical_appearance_name: str = pa.Field(nullable=False)
    colour_group_code: int = pa.Field(nullable=False)
    colour_group_name: str = pa.Field(nullable=False)

    class Config:
        coerce = True


articles_df = ArticleSchema.validate(articles_df)
customers_df = CustomerSchema.validate(customers_df)
transactions_df = TransactionSchema.validate(transactions_df)
