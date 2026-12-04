from flask import Blueprint, jsonify
from crud import urun_crud
bp = Blueprint("raporlar", __name__, url_prefix="/raporlar")

@bp.route("/kritik", methods=["GET"])
def kritik_rapor():
    urunler = urun_crud.kritik_stok_raporu()
    return jsonify([urun.model_dump() for urun in urunler])


@bp.route("/toplam", methods=["GET"])
def total_rapor():
    toplam = urun_crud.toplam_deger()
    return jsonify(toplam=toplam,
                   mesaj=f"Toplam envanter değeri: {toplam:.2f} TL")

