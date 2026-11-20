# from datetime import date, timedelta

# # Constants
# LAST_DATE = date(2020, 9, 22)  # Tuesday
# TEST_WEEK = 0
# VALIDATION_WEEKS = [-4, -3, -2, -1]


# def week_id(d: date) -> int:
#     """Calculate the week ID for a given date.Wednesday-to-Tuesday weeks ending on 2020-09-22 (Week 0)."""
#     delta_days = (LAST_DATE - d).days
#     return -(delta_days // 7)


# def week_start(w: int) -> date:
#     """to Get the start date (Wednesday cutoff T) for a given week ID."""
#     start_of_week_zero = LAST_DATE - timedelta(days=6)
#     return start_of_week_zero + timedelta(weeks=w)


# def run_tests():
#     print("Running calendar validation tests...")

#     # Test 1: Specific week_start values
#     assert week_start(0) == date(2020, 9, 16), (
#         f"Expected 2020-09-16, got {week_start(0)}"
#     )
#     assert week_start(-1) == date(2020, 9, 9), (
#         f"Expected 2020-09-09, got {week_start(-1)}"
#     )
#     assert week_start(-4) == date(2020, 8, 19), (
#         f"Expected 2020-08-19, got {week_start(-4)}"
#     )
#     print("✓ Specific week_start date assertions passed.")

#     # Test 2: Every week_start is a Wednesday (weekday() == 2)
#     for w in range(-50, 5):
#         ws = week_start(w)
#         assert ws.weekday() == 2, (
#             f"Week {w} start date {ws} is not a Wednesday (weekday={ws.weekday()})"
#         )
#     print("✓ All tested week_start dates are Wednesdays.")

#     # Test 3: Round-trip properties for week_id and week_start boundaries
#     for w in range(-52, 10):
#         ws = week_start(w)
#         we = ws + timedelta(days=6)
#         assert week_id(ws) == w, f"week_id(week_start({w})) failed: got {week_id(ws)}"
#         assert week_id(we) == w, f"week_id(week_end({w})) failed: got {week_id(we)}"
#     print("✓ Round-trip week_id boundary tests passed.")

#     print("\nAll calendar tests passed successfully! 🎉")


# # import polars as pl

# # # Assuming transactions_df is already loaded
# # # LAST_DATE = 2020-09-22
# # last_date = date(2020, 9, 22)

# # transactions_df = transactions_df.with_columns(
# #     week_id=(-((pl.lit(last_date) - pl.col("t_dat")).dt.total_days() // 7)).cast(
# #         pl.Int32
# #     )
# # )


# if __name__ == "__main__":
#     run_tests()
