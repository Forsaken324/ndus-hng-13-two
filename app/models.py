from sqlmodel import SQLModel, Field
import uuid
from datetime import datetime

class Country(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(max_length=250)
    capital: str | None = Field(default=None, max_length=256)
    region: str | None = Field(default=None, max_length=256)
    population: int
    currency_code: str | None = Field(default=None, max_length=3)
    exchange_rate: float | None = Field(default=None)
    estimated_gdp: float
    flag_url: str | None = None
    last_refreshed_at: datetime

    