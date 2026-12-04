import logging
from decimal import Decimal

from sqlalchemy.orm import selectinload
from sqlmodel import func, select

from crud.ortak import KategoriBulunamadi, UrunBulunamadi, kaydet, oturum
from models import Envanter

logger = logging.getLogger(__name__)

KRITIK_STOK_ESIGI = 5


def urun_getir(urun_id):
    with oturum() as session:
        urun = session.get(Envanter, urun_id, options=[(selectinload(Envanter.kategori))]) # type: ignore[arg-type]
        if urun is None:
            raise UrunBulunamadi(f"{urun_id} numaralı ürün bulunamadı")
        return urun


def urun_listele(aranan=None, kategori_id=None):
    with oturum() as session:
        sorgu = select(Envanter).options(selectinload(Envanter.kategori)) # type: ignore[arg-type]
        if aranan:
            sorgu = sorgu.where(Envanter.ad.icontains(aranan))
        if kategori_id is not None:
            sorgu = sorgu.where(Envanter.kategori_id == kategori_id)
        return session.exec(sorgu).all()


def urun_ekle(data):
    urun = Envanter.model_validate({
        "ad": data["ad"],
        "kategori_id": data.get("kategori_id"),
        "stok": data["stok"],
        "fiyat": data["fiyat"],
    })
    with oturum() as session:
        kaydet(session, urun, f"{urun.kategori_id} numaralı kategori bulunamadı")
        logger.info("Ürün Eklendi: id=%s", urun.id)
        return urun


def urun_sil(urun_id):
    with oturum() as session:
        urun = session.get(Envanter, urun_id)
        if urun is None:
            raise UrunBulunamadi(f"{urun_id} numaralı ürün bulunamadı")
        session.delete(urun)
        session.commit()
        logger.info("Ürün Silindi: id=%s", urun_id)
        return True


def urun_guncelle(urun_id, stok, fiyat):
    with oturum() as session:
        urun = session.get(Envanter, urun_id)
        if urun is None:
            raise UrunBulunamadi(f"{urun_id} numaralı ürün bulunamadı")
        Envanter.model_validate(
            {**urun.model_dump(), "stok": stok, "fiyat": fiyat})
        urun.stok = stok
        urun.fiyat = fiyat
        kaydet(session, urun)
        logger.info("Ürün Güncellendi: id=%s", urun.id)
        return urun


def kritik_stok_raporu():
    with oturum() as session:
        sorgu = select(Envanter).where(Envanter.stok < KRITIK_STOK_ESIGI)
        return session.exec(sorgu).all()


def toplam_deger():
    with oturum() as session:
        sorgu = select(func.sum(Envanter.stok * Envanter.fiyat))
        toplam = session.exec(sorgu).one()
        return toplam if toplam is not None else Decimal("0")
