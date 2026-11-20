import argparse
import hashlib
import json
from datetime import date
from pathlib import Path

import polars as pl


def compute_sha256(file_path: Path) -> str:
    """Computes the SHA-256 hash of a file efficiently in chunks."""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(65536), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()


def generate_subset(n_customers: int, seed: int):
    DATA_DIR = Path("data/processed/full")
    OUT_DIR = Path("data/processed/subset_v1")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading full processed datasets...")
    customers = pl.read_parquet(DATA_DIR / "customers.parquet")
    articles = pl.read_parquet(DATA_DIR / "articles.parquet")
    transactions = pl.read_parquet(DATA_DIR / "transactions.parquet")

    print(
        f"Sampling {n_customers:,} customers with seed={seed} (including zero-purchase cold start)..."
    )
    # Sample customers deterministically (shuffle=False keeps initial relative order before sampling seed)
    sampled_customers = customers.sample(
        n=min(n_customers, customers.height), seed=seed, shuffle=False
    )
    sampled_cust_indices = sampled_customers.select("cust_idx")

    print(
        "Filtering transactions by date window (2019-08-01 .. 2020-09-22) and sampled customers..."
    )
    start_date = date(2019, 8, 1)
    end_date = date(2020, 9, 22)

    filtered_transactions = transactions.join(
        sampled_cust_indices, on="cust_idx", how="inner"
    ).filter((pl.col("t_dat") >= start_date) & (pl.col("t_dat") <= end_date))

    print(f"Writing subset outputs to {OUT_DIR}...")
    tx_path = OUT_DIR / "transactions.parquet"
    cus_path = OUT_DIR / "customers.parquet"
    art_path = OUT_DIR / "articles.parquet"
    manifest_path = OUT_DIR / "manifest.json"

    filtered_transactions.write_parquet(tx_path)
    sampled_customers.write_parquet(cus_path)
    articles.write_parquet(art_path)

    print("Computing file hashes for manifest...")
    file_hashes = {
        "transactions.parquet": compute_sha256(tx_path),
        "customers.parquet": compute_sha256(cus_path),
        "articles.parquet": compute_sha256(art_path),
    }

    manifest = {
        "version": "subset_v1",
        "date_range": ["2019-08-01", "2020-09-22"],
        "n_customers": sampled_customers.height,
        "seed": seed,
        "n_transactions": filtered_transactions.height,
        "segment_mix_at_cutoffs": {},  # Will be populated after Step 1.7
        "file_hashes": file_hashes,
    }

    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=4)

    print(f"Success! Subset generated and manifest saved at {manifest_path}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate a reproducible data subset.")
    parser.add_argument(
        "--n-customers",
        type=int,
        default=200000,
        help="Number of customers to sample (default: 200,000 for 16GB RAM)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for deterministic customer sampling",
    )
    args = parser.parse_args()

    generate_subset(n_customers=args.n_customers, seed=args.seed)
