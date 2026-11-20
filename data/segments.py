import json
from datetime import date, timedelta
from pathlib import Path

import polars as pl
from timesplit import eval_cutoffs, history_before


def customer_segment(
    tx: pl.DataFrame, customers: pl.DataFrame, cutoff: date
) -> pl.DataFrame:
    """
    Classifies each customer into 'active', 'lapsed', or 'new' based on history_before(tx, cutoff).
      - active: >= 1 purchase in the 12 weeks before cutoff
      - lapsed: purchases exist in history, but none in the 12 weeks before cutoff
      - new: no purchases before cutoff
    """
    hist = history_before(tx, cutoff)
    twelve_weeks_ago = cutoff - timedelta(weeks=12)

    # Customers with any purchase in history
    hist_all = hist.select("cust_idx").unique().with_columns(has_history=pl.lit(True))

    # Customers with purchase in the 12 weeks window
    hist_12w = (
        hist.filter(pl.col("t_dat") >= twelve_weeks_ago)
        .select("cust_idx")
        .unique()
        .with_columns(active_12w=pl.lit(True))
    )

    # Merge with base customer table
    return (
        customers.select("cust_idx")
        .join(hist_all, on="cust_idx", how="left")
        .join(hist_12w, on="cust_idx", how="left")
        .with_columns(
            segment=pl.when(pl.col("active_12w").fill_null(False))
            .then(pl.lit("active"))
            .when(pl.col("has_history").fill_null(False))
            .then(pl.lit("lapsed"))
            .otherwise(pl.lit("new"))
        )
        .select("cust_idx", "segment")
    )


def item_segment(
    tx: pl.DataFrame, articles: pl.DataFrame, cutoff: date
) -> pl.DataFrame:
    """
    Classifies each article into 'new' or 'established' based on history_before(tx, cutoff).
      - new: first sale within 2 weeks before cutoff, or never sold
      - established: first sale more than 2 weeks before cutoff
    """
    hist = history_before(tx, cutoff)
    two_weeks_ago = cutoff - timedelta(weeks=2)

    # First sale date per article in history
    first_sales = hist.group_by("article_id").agg(first_sale=pl.col("t_dat").min())

    return (
        articles.select("article_id")
        .join(first_sales, on="article_id", how="left")
        .with_columns(
            segment=pl.when(
                pl.col("first_sale").is_null() | (pl.col("first_sale") >= two_weeks_ago)
            )
            .then(pl.lit("new"))
            .otherwise(pl.lit("established"))
        )
        .select("article_id", "segment")
    )


def run_segment_tests():
    print("Running segment tests on handmade dataset...")

    cutoff = date(2020, 9, 16)

    # Handmade transactions
    # Customer 0: Active (purchase within 12 weeks)
    # Customer 1: Lapsed (purchase long ago, none in 12 weeks)
    # Customer 2: New (no purchases before cutoff)
    tx_data = pl.DataFrame(
        {
            "t_dat": [date(2020, 9, 1), date(2020, 5, 1)],
            "cust_idx": [0, 1],
            "article_id": [101, 102],
            "price": [10.0, 15.0],
            "channel": [1, 1],
            "quantity": [1, 1],
            "week_id": [0, -16],
        }
    )

    customers_data = pl.DataFrame(
        {
            "cust_idx": [0, 1, 2],
            "FN": [1, 0, 1],
            "Active": [1, 0, 1],
            "club_member_status": ["ACTIVE", "NONE", "ACTIVE"],
            "fashion_news_frequency": ["Regular", "NONE", "Regular"],
            "age": [25, 30, 35],
            "postal_code": ["12345", "12345", "12345"],
        }
    )

    articles_data = pl.DataFrame(
        {
            "article_id": [101, 102, 103],
            "product_code": [1, 2, 3],
            "prod_name": ["A", "B", "C"],
            "product_type_no": [1, 1, 1],
            "product_type_name": ["T", "T", "T"],
            "product_group_name": ["G", "G", "G"],
            "graphical_appearance_no": [1, 1, 1],
            "graphical_appearance_name": ["X", "X", "X"],
            "colour_group_code": [1, 1, 1],
            "colour_group_name": ["Red", "Red", "Red"],
        }
    )

    # Test 1: Customer segmentation logic
    c_seg = customer_segment(tx_data, customers_data, cutoff)
    assert c_seg.filter(pl.col("cust_idx") == 0)["segment"].item() == "active"
    assert c_seg.filter(pl.col("cust_idx") == 1)["segment"].item() == "lapsed"
    assert c_seg.filter(pl.col("cust_idx") == 2)["segment"].item() == "new"
    print("✓ Customer segmentation correctly assigned active, lapsed, and new.")

    # Test 2: Item segmentation logic
    # Article 101: sold on Sept 1 (within 2 weeks of Sept 16) -> new
    # Article 102: sold on May 1 (more than 2 weeks) -> established
    # Article 103: never sold -> new
    i_seg = item_segment(tx_data, articles_data, cutoff)
    assert i_seg.filter(pl.col("article_id") == 101)["segment"].item() == "new"
    assert i_seg.filter(pl.col("article_id") == 102)["segment"].item() == "established"
    assert i_seg.filter(pl.col("article_id") == 103)["segment"].item() == "new"
    print("✓ Item segmentation correctly assigned new and established.")

    # Test 3: Leakage resistance (adding future rows >= cutoff does not change segments)
    future_row = pl.DataFrame(
        {
            "t_dat": [date(2020, 9, 20)],
            "cust_idx": [2],  # Future purchase for customer 2
            "article_id": [103],
            "price": [10.0],
            "channel": [1],
            "quantity": [1],
            "week_id": [0],
        }
    )
    tx_polluted = pl.concat([tx_data, future_row])
    c_seg_polluted = customer_segment(tx_polluted, customers_data, cutoff)
    assert c_seg.frame_equal(c_seg_polluted), (
        "Leakage detected: future rows altered customer segments!"
    )
    print("✓ Segment calculation is strictly immune to future transaction leakage.")

    # Test 4: Exhaustiveness (every customer and article gets exactly one segment)
    assert c_seg.height == customers_data.height
    assert c_seg.filter(pl.col("segment").is_null()).height == 0
    assert i_seg.height == articles_data.height
    assert i_seg.filter(pl.col("segment").is_null()).height == 0
    print("✓ Exhaustiveness test passed: all entities mapped to exactly one segment.")


def update_manifest_and_eda():
    SUBSET_DIR = Path("data/processed/subset_v1")
    if not SUBSET_DIR.exists():
        print("Subset directory not found. Skipping manifest/EDA update.")
        return

    print("\nComputing segment mix across evaluation cutoffs...")
    tx = pl.read_parquet(SUBSET_DIR / "transactions.parquet")
    customers = pl.read_parquet(SUBSET_DIR / "customers.parquet")
    articles = pl.read_parquet(SUBSET_DIR / "articles.parquet")

    cutoffs = eval_cutoffs(include_test=True)
    segment_mix_summary = {}

    eda_lines = ["\n## Segment Mix at Evaluation Cutoffs\n"]

    for w_id, cutoff in cutoffs:
        c_seg = customer_segment(tx, customers, cutoff)
        i_seg = item_segment(tx, articles, cutoff)

        c_counts = c_seg.group_by("segment").len().to_dict(as_series=False)
        i_counts = i_seg.group_by("segment").len().to_dict(as_series=False)

        c_dict = {
            seg: count for seg, count in zip(c_counts["segment"], c_counts["len"])
        }
        i_dict = {
            seg: count for seg, count in zip(i_counts["segment"], i_counts["len"])
        }

        segment_mix_summary[f"week_{w_id}"] = {
            "cutoff": str(cutoff),
            "customer_segments": c_dict,
            "item_segments": i_dict,
        }

        eda_lines.append(f"### Week {w_id} (Cutoff: {cutoff})")
        eda_lines.append(f"- **Customers**: {c_dict}")
        eda_lines.append(f"- **Articles**: {i_dict}\n")

    # Update manifest.json
    manifest_path = SUBSET_DIR / "manifest.json"
    with open(manifest_path, "r") as f:
        manifest = json.load(f)

    manifest["segment_mix_at_cutoffs"] = segment_mix_summary

    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=4)

    # Append to docs/eda.md
    eda_path = Path("docs/eda.md")
    eda_path.parent.mkdir(parents=True, exist_ok=True)
    with open(eda_path, "a") as f:
        f.write("\n".join(eda_lines))

    print("Successfully updated manifest.json and docs/eda.md with segment mixes!")


if __name__ == "__main__":
    run_segment_tests()
    update_manifest_and_eda()
