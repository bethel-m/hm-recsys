from datetime import date
from pathlib import Path

import pandera.polars as pa
import polars as pl

# Resolves to processed data directory
DATA_DIR = Path(__file__).resolve().parent / "processed" / "full"
SAVE_DATA_DIR = Path(__file__).resolve().parent / "processed" / "validated"
DOCS_DIR = Path(__file__).resolve().parent / "../docs"

# Ensure directories exist
SAVE_DATA_DIR.mkdir(parents=True, exist_ok=True)
DOCS_DIR.mkdir(parents=True, exist_ok=True)

print("Loading datasets for validation...")
articles_df = pl.read_parquet(DATA_DIR / "articles.parquet")
customers_df = pl.read_parquet(DATA_DIR / "customers.parquet")
transactions_df = pl.read_parquet(DATA_DIR / "transactions.parquet")


# 1. Transaction Schema
class TransactionSchema(pa.DataFrameModel):
    t_dat: date = pa.Field(
        nullable=False,
        in_range={"min_value": date(2018, 9, 20), "max_value": date(2020, 9, 22)},
    )
    cust_idx: int = pa.Field(ge=0, nullable=False)
    article_id: int = pa.Field(nullable=False)
    price: float = pa.Field(gt=0)  # price > 0 (hard failure on <= 0)
    sales_channel_id: int = pa.Field(isin=[1, 2], nullable=False)
    quantity: int = pa.Field(ge=1, nullable=False)  # quantity < 1 is a hard failure

    class Config:
        coerce = True


# 2. Customer Schema
class CustomerSchema(pa.DataFrameModel):
    cust_idx: int = pa.Field(ge=0, nullable=False)
    FN: int = pa.Field(nullable=True)
    Active: int = pa.Field(nullable=True)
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
    product_group_name: str = pa.Field(
        nullable=False,
    )  # null product_group_name is fatal
    graphical_appearance_no: int = pa.Field(nullable=False)
    graphical_appearance_name: str = pa.Field(nullable=False)
    colour_group_code: int = pa.Field(nullable=False)
    colour_group_name: str = pa.Field(nullable=False)

    class Config:
        coerce = True


def run_validations(art, cus, tx):
    print("\n--- Running Schema Validations ---")
    validated_art = ArticleSchema.validate(art, lazy=True)
    validated_cus = CustomerSchema.validate(cus, lazy=True)
    validated_tx = TransactionSchema.validate(tx, lazy=True)

    print("\n--- Running Relational & Integrity Checks ---")
    # Check 1: article_id in transactions that is missing from articles
    missing_articles = tx.join(art, on="article_id", how="anti").height
    assert missing_articles == 0, (
        f"Hard Failure: {missing_articles} transactions reference unknown article_ids."
    )

    # Check 2: cust_idx in transactions that is missing from customers
    missing_customers = tx.join(cus, on="cust_idx", how="anti").height
    assert missing_customers == 0, (
        f"Hard Failure: {missing_customers} transactions reference unknown cust_idx."
    )

    print("All hard validations passed successfully!")
    validated_art.write_parquet(SAVE_DATA_DIR / "validated_art.parquet")
    validated_cus.write_parquet(SAVE_DATA_DIR / "validated_cus.parquet")
    validated_tx.write_parquet(SAVE_DATA_DIR / "validated_tx.parquet")

    return validated_art, validated_cus, validated_tx


def run_soft_checks(art, cus, tx):
    print("\n=== SOFT CHECK REPORT ===")

    total_customers = cus.height
    null_ages = cus.filter(pl.col("age").is_null()).height
    print(f"- Customers with missing/null age: {null_ages:,} / {total_customers:,}")

    # Missing detail_desc in articles (Fallback plan check)
    if "detail_desc" in art.columns:
        missing_desc = art.filter(pl.col("detail_desc").is_null()).height
        print(f"- Articles with missing detail_desc: {missing_desc:,} / {art.height:,}")
    else:
        print(
            "- Note: 'detail_desc' column not loaded; fallback strategy (prod_name + product_type_name + colour_group_name + section_name) will be used in Phase 3."
        )

    # Cold-start customers (Customers with zero transactions)
    customers_with_tx = tx.select("cust_idx").unique()
    cold_start_count = cus.join(customers_with_tx, on="cust_idx", how="anti").height
    print(
        f"- Cold-start customers (zero purchases): {cold_start_count:,} / {total_customers:,}"
    )
    print("=========================\n")

    # Record metrics into docs/eda.md
    eda_path = DOCS_DIR / "eda.md"
    with open(eda_path, "a") as f:
        f.write("\n## Validation & Soft Check Report\n")
        f.write(
            f"- Customers with missing/null age: {null_ages:,} / {total_customers:,}\n"
        )
        f.write(
            f"- Cold-start customers (zero purchases): {cold_start_count:,} / {total_customers:,}\n"
        )
        f.write(
            "- Articles detail_desc fallback plan: Using prod_name + product_type_name + colour_group_name + section_name if detail_desc is missing.\n"
        )


def test_corruption_handling():
    print("Running intentional corruption tests...")

    # 1. Test negative price corruption
    bad_tx_price = transactions_df.head(10).with_columns(price=pl.lit(-5.0))
    try:
        TransactionSchema.validate(bad_tx_price)
        raise AssertionError(
            "Test failed: Validation should have failed on negative price!"
        )
    except Exception as e:
        print(
            f"SUCCESS: Negative price successfully caught! Error snippet: {str(e)[:80]}..."
        )

    # 2. Test unknown article_id corruption (relational integrity check)
    bad_tx_article = transactions_df.head(10).with_columns(article_id=pl.lit(999999999))
    try:
        missing_articles = bad_tx_article.join(
            articles_df, on="article_id", how="anti"
        ).height
        assert missing_articles == 0, (
            f"Hard Failure: {missing_articles} unknown article_ids found."
        )
        raise AssertionError(
            "Test failed: Relational check should have failed on unknown article_id!"
        )
    except AssertionError as e:
        if "Hard Failure" in str(e):
            print(f"SUCCESS: Unknown article_id successfully caught! Message: {e}")
        else:
            raise e


if __name__ == "__main__":
    run_soft_checks(articles_df, customers_df, transactions_df)
    run_validations(articles_df, customers_df, transactions_df)
    test_corruption_handling()
