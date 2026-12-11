import datetime as dt
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class ExportModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, frozen=True)


class Gps(ExportModel):
    latitude: float
    longitude: float


class Address(ExportModel):
    city: str
    street: str
    house_number: str
    zip: str
    gps: Gps


class Email(ExportModel):
    email: str
    role: str


class Phone(ExportModel):
    country_code: str
    number: str
    role: str


class OpeningDay(ExportModel):
    name: str
    date: dt.date
    from_: str = Field(alias="from")
    to: str
    status: Literal["Otevřeno", "Zavřeno"]


class Store(ExportModel):
    id: str
    los_id: str
    ic: int
    name: str
    description: str
    address: Address
    emails: list[Email]
    phones: list[Phone] = []
    url: str
    image: str
    opening_hours: str
    opening_hours_original: list[OpeningDay]
    opening_hours_raw: list[OpeningDay]
    filters: list[str]


class StoreExport(ExportModel):
    export_date: dt.datetime
    premises: list[Store]


class Chunk(BaseModel):
    store_id: str
    name: str
    text: str
