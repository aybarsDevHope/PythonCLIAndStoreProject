import os
from decimal import Decimal

from dotenv import load_dotenv
from sqlmodel import Field, SQLModel, create_engine, Relationship


class Kategoriler(SQLModel, table=True):
    __tablename__ = "kategoriler"
    id: int | None = Field(default=None, primary_key=True)
    ad: str = Field(max_length=50, unique=True)

    envanterler: list["Envanter"] = Relationship(back_populates="kategori",
                                                 sa_relationship_kwargs={"passive_deletes": "all"})


class Envanter(SQLModel, table=True):
    __tablename__ = "envanter"

    id: int | None = Field(default=None, primary_key=True)
    ad: str = Field(max_length=100)
    stok: int
    fiyat: Decimal = Field(max_digits=10, decimal_places=2)
    kategori_id: int | None = Field(foreign_key="kategoriler.id", default=None)

    kategori: Kategoriler | None = Relationship(back_populates="envanterler")


load_dotenv()
engine = create_engine(os.environ["DATABASE_URL"], echo=False)
