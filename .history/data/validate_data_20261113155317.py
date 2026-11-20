import pandera.polars as pa
import polars as pl

# data to validate
df = pl.DataFrame(
    {
        "column1": [1, 2, 3],
        "column2": [1.1, 1.2, 1.3],
        "column3": ["a", "b", "c"],
    }
)

schema = pa.DataFrameSchema(
    {
        "column1": pa.Column(int, pa.Check.ge(0)),
        "column2": pa.Column(float, pa.Check.lt(10)),
        "column3": pa.Column(
            str,
            [
                pa.Check.isin([*"abc"]),
                pa.Check(lambda series: series.str.len() == 1),
            ],
        ),
    }
)

validated_df = schema.validate(df)
print(validated_df)
