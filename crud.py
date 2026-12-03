import logging
from contextlib import contextmanager
from decimal import Decimal

from sqlalchemy.exc import OperationalError
from sqlmodel import Session, func, select

from models import Envanter, engine

logger = logging.getLogger(__name__)

KRITIK_STOK_ESIGI = 5


class VeritabaniHatasi(Exception):
    pass


class UrunBulunamadi(Exception):
    pass


@contextmanager
def oturum():
    try:
        with Session(engine) as session:
            yield session
    except OperationalError as e:
        logger.exception("Veritabanı bağlantı hatası: %s", e.orig)
        raise VeritabaniHatasi("Veritabanına bağlanılamadı") from e


def urun_getir(urun_id):
    with oturum() as session:
        urun = session.get(Envanter, urun_id)
        if urun is None:
            raise UrunBulunamadi(f"{urun_id} numaralı ürün bulunamadı")
        return urun


def urun_listele(aranan=None):
    with oturum() as session:
        sorgu = select(Envanter)
        if aranan:
            sorgu = sorgu.where(Envanter.ad.icontains(aranan))
        return session.exec(sorgu).all()


def urun_ekle(data):
    urun = Envanter.model_validate({
        "ad": data["ad"],
        "kategori": data["kategori"],
        "stok": data["stok"],
        "fiyat": data["fiyat"],
    })
    with oturum() as session:
        session.add(urun)
        session.commit()
        session.refresh(urun)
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
        session.add(urun)
        session.commit()
        session.refresh(urun)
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
