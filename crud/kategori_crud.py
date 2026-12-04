import logging

from sqlalchemy.exc import IntegrityError
from sqlmodel import select

from crud.ortak import KategoriBulunamadi, KayitCakismasi, kaydet, oturum
from models import Kategoriler

logger = logging.getLogger(__name__)



def kategori_getir(kategori_id):
    with oturum() as session:
        kategori = session.get(Kategoriler, kategori_id)
        if kategori is None:
            raise KategoriBulunamadi(f"{kategori_id} numaralı kategori bulunamadı")
        return kategori


def kategori_listele(aranan=None):
    with oturum() as session:
        sorgu = select(Kategoriler)
        if aranan:
            sorgu = sorgu.where(Kategoriler.ad.icontains(aranan))
        return session.exec(sorgu).all()


def kategori_ekle(data):
    kategori = Kategoriler.model_validate({
        "ad": data["ad"]
    })
    with oturum() as session:
        kaydet(session, kategori, f"'{kategori.ad}' adında kategori zaten var")
        logger.info("Kategori Eklendi: id=%s", kategori.id)
        return kategori


def kategori_sil(kategori_id):
    with oturum() as session:
        kategori = session.get(Kategoriler, kategori_id)
        if kategori is None:
            raise KategoriBulunamadi(f"{kategori_id} numaralı kategori bulunamadı")
        session.delete(kategori)
        try:
            session.commit()
        except IntegrityError as e:
            session.rollback()
            raise KayitCakismasi(
                "Bu kategoride ürünler var, önce ürünleri silin veya başka kategoriye taşıyın"
            ) from e
        logger.info("Kategori Silindi: id=%s", kategori_id)
        return True



def kategori_guncelle(kategori_id, ad):
    with oturum() as session:
        kategori = session.get(Kategoriler, kategori_id)
        if kategori is None:
            raise KategoriBulunamadi(f"{kategori_id} numaralı kategori bulunamadı")
        Kategoriler.model_validate(
            {**kategori.model_dump(), "ad": ad})
        kategori.ad = ad
        kaydet(session, kategori, f"'{ad}' adında kategori zaten var")
        logger.info("Kategori Güncellendi: id=%s", kategori.id)
        return kategori
