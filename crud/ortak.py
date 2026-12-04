import logging
from contextlib import contextmanager

from sqlalchemy.exc import IntegrityError, OperationalError
from sqlmodel import Session

from models import engine

logger = logging.getLogger(__name__)


class VeritabaniHatasi(Exception):
    pass


class UrunBulunamadi(Exception):
    pass


class KategoriBulunamadi(Exception):
    pass


class KayitCakismasi(Exception):
    pass


@contextmanager
def oturum():
    try:
        with Session(engine) as session:
            yield session
    except OperationalError as e:
        logger.exception("Veritabanı bağlantı hatası: %s", e.orig)
        raise VeritabaniHatasi("Veritabanına bağlanılamadı") from e


def kaydet(session, nesne, hata_mesaji="Kayıt veritabanı kuralını ihlal ediyor",
           hata_sinifi=KayitCakismasi):
    session.add(nesne)
    try:
        session.commit()
    except IntegrityError as e:
        session.rollback()
        logger.warning("Bütünlük hatası: %s", e.orig)
        raise hata_sinifi(hata_mesaji) from e
    session.refresh(nesne)
    return nesne
