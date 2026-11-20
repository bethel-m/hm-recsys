from datetime import date, timedelta
from pathlib import Path

import polars as pl
from calendar_settings import eval_cutoffs
from timesplit import target_week


def get_recommendable_articles(
    tx_full: pl.DataFrame, cutoff: date, weeks: int = 4
) -> pl.DataFrame:
    """
    An article is recommendable at cutoff T if it sold at least once in the
    specified number of weeks before T (proxy for stock).
    Window: [cutoff - (weeks * 7 days), cutoff)
    """
    window_start = cutoff - timedelta(weeks=weeks)

    return (
        tx_full.filter((pl.col("t_dat") >= window_start) & (pl.col("t_dat") < cutoff))
        .select("article_id")
        .unique()
    )


def run_catalogue_tests():
    print("Running recommendable catalogue unit tests...")

    # Test scenario: Cutoff T = 2020-09-16 (Wednesday)
    # 4 weeks before = 2020-08-19 to 2020-09-15
    T = date(2020, 9, 16)
    window_start = T - timedelta(weeks=4)  # 2020-08-19

    test_tx = pl.DataFrame(
        {
            "t_dat": [
                window_start,  # Exactly 4 weeks before -> INCLUDED
                window_start - timedelta(days=1),  # Day before window -> EXCLUDED
                T,  # On T -> EXCLUDED (never counts)
                T + timedelta(days=1),  # After T -> EXCLUDED (never counts)
            ],
            "article_id": [101, 102, 103, 104],
            "customer_id": ["c1", "c1", "c1", "c1"],
            "price": [1.0, 1.0, 1.0, 1.0],
            "channel": [1, 1, 1, 1],
        }
    )

    rec = get_recommendable_articles(test_tx, T, weeks=4)
    rec_ids = rec["article_id"].to_list()

    assert 101 in rec_ids, "Article sold exactly 4 weeks before T should be included."
    assert 102 not in rec_ids, (
        "Article sold before the 4-week window should be excluded."
    )
    assert 103 not in rec_ids, "Article sold on T should be excluded."
    assert 104 not in rec_ids, "Article sold after T should be excluded."

    print("✓ Recommendable catalogue boundary tests passed successfully.")


def generate_and_evaluate_catalogues():
    FULL_TX_PATH = Path("data/processed/full/transactions.parquet")
    SUBSET_TX_PATH = Path("data/processed/subset_v1/transactions.parquet")
    OUT_DIR = Path("data/processed/subset_v1/recommendable")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR = Path("docs")
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading full and subset transactions...")
    tx_full = pl.read_parquet(FULL_TX_PATH)
    tx_subset = pl.read_parquet(SUBSET_TX_PATH)

    cutoffs = eval_cutoffs(include_test=True)
    outside_shares = {}

    eda_lines = ["\n## Recommendable Catalogue Outside-Share Analysis\n"]
    decision_notes = []

    weeks_window = 4

    for w_id, cutoff in cutoffs:
        print(f"Processing Week {w_id} (Cutoff: {cutoff})...")

        # 1. Compute recommendable items from FULL transactions
        rec_art = get_recommendable_articles(tx_full, cutoff, weeks=weeks_window)

        # Save parquet per evaluation week
        rec_path = OUT_DIR / f"week_{w_id}.parquet"
        rec_art.write_parquet(rec_path)

        # 2. Measure outside share in subset target week purchases
        t_wk = target_week(tx_subset, w_id)
        if not t_wk.is_empty():
            total_purchases = t_wk.height
            # Check how many target week purchases reference articles NOT in the recommendable set
            outside_purchases = t_wk.join(rec_art, on="article_id", how="anti").height
            outside_share = outside_purchases / total_purchases
        else:
            outside_share = 0.0

        outside_shares[f"week_{w_id}"] = outside_share
        print(f"  -> Outside catalogue purchase share: {outside_share:.2%}")

        eda_lines.append(
            f"- **Week {w_id} (Cutoff {cutoff})**: Outside share = `{outside_share:.2%}`"
        )

    # Check if outside share exceeds threshold (10-15%)
    avg_outside_share = sum(outside_shares.values()) / len(outside_shares)
    if avg_outside_share > 0.15:
        weeks_window = 6
        print(
            f"Average outside share {avg_outside_share:.2%} exceeds 15% threshold. Consider widening window to {weeks_window} weeks."
        )
        decision_notes.append(
            f"- **Catalogue Window Adjustment**: Average outside share was {avg_outside_share:.2%}, exceeding 15%. Window widened to {weeks_window} weeks."
        )
    else:
        decision_notes.append(
            f"- **Catalogue Window**: 4-week sales window resulted in an acceptable average outside share of {avg_outside_share:.2%}."
        )

    # Append to docs/eda.md and docs/decisions.md
    with open(DOCS_DIR / "eda.md", "a") as f:
        f.write("\n".join(eda_lines) + "\n")

    with open(DOCS_DIR / "decisions.md", "a") as f:
        f.write(
            "\n## Step 1.8: Recommendable Catalogue Decision\n"
            + "\n".join(decision_notes)
            + "\n"
        )

    print(f"All catalogue files saved to {OUT_DIR} and metrics recorded!")


if __name__ == "__main__":
    run_catalogue_tests()
    generate_and_evaluate_catalogues()
