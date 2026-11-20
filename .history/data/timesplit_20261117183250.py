# from calendar import TEST_WEEK, VALIDATION_WEEKS, week_start
# from datetime import date

# import polars as pl


# def history_before(tx: pl.DataFrame, cutoff: date) -> pl.DataFrame:
#     """Returns all transaction rows strictly before the cutoff date."""
#     return tx.filter(pl.col("t_dat") < cutoff)


# def target_week(tx: pl.DataFrame, w_id: int) -> pl.DataFrame:
#     """Returns all transaction rows falling exactly within the given week_id."""
#     start = week_start(w_id)
#     end = start + pl.duration(days=6)  # Tuesday end date
#     return tx.filter((pl.col("t_dat") >= start) & (pl.col("t_dat") <= end))


# def eval_cutoffs(include_test: bool = False) -> list[tuple[int, date]]:
#     """
#     Returns a list of (week_id, cutoff_date) pairs for validation.
#     The cutoff for any week is its start date (Wednesday).
#     """
#     weeks = VALIDATION_WEEKS.copy()
#     if include_test:
#         weeks.append(TEST_WEEK)

#     return [(w, week_start(w)) for w in weeks]


# # --- Leakage & Correctness Tests ---
# def run_leakage_tests(tx: pl.DataFrame):
#     print("Running time-split and leakage tests across weeks -4 to 0...")

#     all_weeks = list(range(-4, 1))  # -4, -3, -2, -1, 0

#     for w in all_weeks:
#         T = week_start(w)
#         hist = history_before(tx, T)
#         t_wk = target_week(tx, w)

#         # Test 1: history_before max date must be strictly less than cutoff T
#         if not hist.is_empty():
#             max_date = hist.select(pl.col("t_dat").max()).item()
#             assert max_date < T, (
#                 f"Leakage detected in week {w}: max date {max_date} >= cutoff {T}"
#             )

#         # Test 2: adding fake future rows dated >= T does not change history_before(tx, T)
#         fake_row = pl.DataFrame(
#             {
#                 "t_dat": [T],
#                 "cust_idx": [0],
#                 "article_id": [999999],
#                 "price": [1.0],
#                 "channel": [1],
#                 "quantity": [1],
#                 "week_id": [w],
#             }
#         )
#         tx_polluted = pl.concat([tx, fake_row])
#         hist_polluted = history_before(tx_polluted, T)
#         assert hist.height == hist_polluted.height, (
#             f"Leakage detected in week {w}: future rows contaminated history!"
#         )

#         # Test 3: target_week(tx, w) and history_before(tx, week_start(w)) never overlap
#         if not hist.is_empty() and not t_wk.is_empty():
#             max_hist_date = hist.select(pl.col("t_dat").max()).item()
#             min_target_date = t_wk.select(pl.col("t_dat").min()).item()
#             assert max_hist_date < min_target_date, (
#                 f"Overlap detected in week {w} between history and target week."
#             )

#     print(
#         "All time-split leakage tests passed successfully across all 5 evaluation weeks!"
#     )


# if __name__ == "__main__":
#     # Example test runner using processed transactions
#     from pathlib import Path

#     DATA_DIR = Path("data/processed/full")
#     if (DATA_DIR / "transactions.parquet").exists():
#         transactions_df = pl.read_parquet(DATA_DIR / "transactions.parquet")
#         run_leakage_tests(transactions_df)
#     else:
#         print("transactions.parquet not found. Run previous ingestion steps first.")
