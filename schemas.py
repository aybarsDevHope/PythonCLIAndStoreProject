from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints
from decimal import Decimal

KategoriAdi = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]
UrunAdi = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class KategoriOlustur(BaseModel):
    ad: KategoriAdi


class UrunGuncelle(BaseModel):
    stok: int = Field(ge=0, strict=True)
    fiyat: Decimal = Field(gt=0, max_digits=10, decimal_places=2)


class UrunOlustur(BaseModel):
    ad : UrunAdi
    stok: int = Field(ge=0, strict=True)
    fiyat: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    kategori_id: int | None = Field(gt=0, default=None)