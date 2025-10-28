from sqlmodel import SQLModel, Field
from sqlalchemy import Column
from sqlalchemy.dialects.mysql import DATETIME 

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
    estimated_gdp: float | None = Field(default=None)
    flag_url: str | None = None
    last_refreshed_at: datetime = Field(sa_column=Column(DATETIME(fsp=6, timezone=True))) # the fsp is native to mysql so it needs is special data.

class Currency(SQLModel):
    code: str
    name: str
    symbol: str

class CountryIn(SQLModel):
    name: str
    capital: str
    region: str
    population: int
    currencies: list[Currency] | list
    flat: str | None = None
    independent: bool


class AppStore(SQLModel, table=True):
    id: int = Field(primary_key=True)
    total_countries: int 
    last_refreshed_at: datetime = Field(sa_column=Column(DATETIME(fsp=6, timezone=True)))
