from calendar import week_id  # assuming your code is saved as calendar.py

import polars as pl

# Load validated transactions
tx_df = pl.read_parquet("data/processed/validated/validated_tx.parquet")

# Add week_id column
tx_df = tx_df.with_columns(
    week_id=pl.col("t_dat").map_elements(week_id, return_dtype=pl.Int32)
)

# Save back with the new column
tx_df.write_parquet("data/processed/validated/validated_tx_with_weeks.parquet")
print("Successfully added week_id column to transactions!")
