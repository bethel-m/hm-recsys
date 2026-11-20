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


# define a schema
class TransactionSchema(pa.DataFrameModel):
    t_dat: int = pa.Field(ge=0)
    cust_idx: float = pa.Field(lt=10)
    article_id: str = pa.Field(isin=[*"abc"])
        article_id: str = pa.Field(isin=[*"abc"])
    article_id: str = pa.Field(isin=[*"abc"])


    @pa.check("column3")
    def custom_check(cls, series: pd.Series) -> pd.Series:
        return series.str.len() == 1


# define a schema
class ArticleSchema(pa.DataFrameModel):
    column1: int = pa.Field(ge=0)
    column2: float = pa.Field(lt=10)
    column3: str = pa.Field(isin=[*"abc"])

    @pa.check("column3")
    def custom_check(cls, series: pd.Series) -> pd.Series:
        return series.str.len() == 1


# define a schema
class CustomerSchema(pa.DataFrameModel):
    column1: int = pa.Field(ge=0)
    column2: float = pa.Field(lt=10)
    column3: str = pa.Field(isin=[*"abc"])

    @pa.check("column3")
    def custom_check(cls, series: pd.Series) -> pd.Series:
        return series.str.len() == 1
