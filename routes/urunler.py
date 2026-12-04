import logging
import schemas
from flask import Blueprint, jsonify, request
from pydantic import ValidationError

from crud import urun_crud
from crud.ortak import UrunBulunamadi, VeritabaniHatasi, KayitCakismasi

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    handlers=[logging.StreamHandler(),
              logging.FileHandler("app.log", encoding="utf-8")],
)

bp = Blueprint("urunler", __name__, url_prefix="/urunler")


def urun_json(urun):
    return {
        **urun.model_dump(),
        "kategori_adi": urun.kategori.ad if urun.kategori else None,
    }


@bp.route("", methods=["GET"])
def listele():
    aranan = request.args.get("q")
    kategori_id = request.args.get("kategori_id", type=int)
    urunler = urun_crud.urun_listele(aranan, kategori_id)
    return jsonify([urun_json(urun) for urun in urunler])


@bp.route("/<int:urun_id>", methods=["GET"])
def belirli_urun_getir(urun_id):
    urun = urun_crud.urun_getir(urun_id)
    return jsonify([urun_json(urun) for urun in urun])


@bp.route("", methods=["POST"])
def urun_ekle():
    veri = request.get_json(silent=True)
    ekleme = schemas.UrunOlustur.model_validate(veri)
    urun = urun_crud.urun_ekle(ekleme.model_dump())
    return jsonify(urun.model_dump()), 201


@bp.route("/<int:urun_id>", methods=["PUT"])
def urun_guncelle(urun_id):
    veri = request.get_json(silent=True)
    guncelle = schemas.UrunGuncelle.model_validate(veri)
    urun = urun_crud.urun_guncelle(urun_id, guncelle.stok, guncelle.fiyat)
    return jsonify(urun.model_dump()), 201


@bp.route("/<int:urun_id>", methods=["DELETE"])
def urun_sil(urun_id):
    urun_crud.urun_sil(urun_id)
    return jsonify(mesaj=f"{urun_id} numaralı ürün silindi")

