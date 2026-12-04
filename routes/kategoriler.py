from flask import Blueprint, jsonify, request
from crud import kategori_crud
import schemas

bp = Blueprint("kategoriler", __name__, url_prefix="/kategoriler")


@bp.route("", methods=["GET"])
def kategori_listele():
    aranan = request.args.get("q")
    kategoriler = kategori_crud.kategori_listele(aranan)
    return jsonify([kategoriler.model_dump() for kategori in kategoriler])


@bp.route("", methods=["POST"])
def kategori_ekle():
    veri = request.get_json(silent=True)
    ekleme = schemas.KategoriOlustur.model_validate(veri)
    kategori = kategori_crud.kategori_ekle(ekleme.model_dump())
    return jsonify(kategori.model_dump()), 201


@bp.route("/<int:kategori_id>", methods=["DELETE"])
def kategori_sil(kategori_id):
    kategori_crud.kategori_sil(kategori_id)
    return jsonify(mesaj=f"{kategori_id} numaralı kategori silindi")

