"""Public request/response contract of the forecasting API (Pydantic v2)."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

EXAMPLE = {"loan_format": "PDH", "quarter": "2024Q3",
           "arrears_history": [34500, 33900, 33100, 32400, 31700],
           "over180_share": 0.71, "b91_180_growth": -0.03}


class ForecastRequest(BaseModel):
    # extra="forbid": a misspelt or unexpected field is an error, not silently ignored
    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [EXAMPLE]})

    loan_format: Literal["PDH", "BTL"] = Field(description="PDH = principal dwelling home, BTL = buy-to-let")
    quarter: str = Field(pattern=r"^\d{4}Q[1-4]$", description="Latest observed quarter, e.g. 2024Q3")
    arrears_history: list[float] = Field(min_length=5, max_length=5,
                                         description="Accounts in arrears for the last 5 quarters, OLDEST first")
    over180_share: float = Field(ge=0, le=1, description="Share of arrears accounts more than 180 days behind")
    b91_180_growth: float = Field(ge=-1, le=10, description="Quarter-on-quarter growth of the 91-180 day bucket")


class Forecast(BaseModel):
    loan_format: str
    quarter: str
    target_quarter: str
    current_arrears: float
    predicted_growth: float
    predicted_arrears: float
    rising_arrears_flag: bool
    model_version: str


class BatchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    requests: list[ForecastRequest] = Field(min_length=1, max_length=100)


class BatchForecast(BaseModel):
    model_version: str
    count: int
    forecasts: list[Forecast]
