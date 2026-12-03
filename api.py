import logging
import math

from flask import Flask, jsonify, request
from pydantic import ValidationError

import crud
from crud import UrunBulunamadi, VeritabaniHatasi

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    handlers=[logging.StreamHandler(),
              logging.FileHandler("app.log", encoding="utf-8")],
)

app = Flask(__name__)
app.json.ensure_ascii = False


@app.errorhandler(UrunBulunamadi)
def bulunamadi(e):
    return jsonify(hata=str(e)), 404


@app.errorhandler(VeritabaniHatasi)
def veritabani_hatasi(e):
    return jsonify(hata=str(e)), 503


@app.errorhandler(ValidationError)
def gecersiz_veri(e):
    ilk = e.errors()[0]
    alan = ".".join(str(parca) for parca in ilk["loc"])
    return jsonify(hata=f"Geçersiz değer ({alan}): {ilk['msg']}"), 400


def dogrula(data, alanlar):
    """Hata varsa mesajını, yoksa None döndürüyor"""
    if not isinstance(data, dict):
        return "Geçerli bir JSON gönderilmedi"

    eksik = [alan for alan in alanlar if alan not in data]
    if eksik:
        return f"Eksik alan(lar): {', '.join(eksik)}"

    if "ad" in alanlar:
        ad = data["ad"]
        if not isinstance(ad, str) or not ad.strip():
            return "ad boş olmayan bir metin olmalı"
        if len(ad) > 100:
            return "ad en fazla 100 karakter olabilir"

    if "kategori" in alanlar:
        kategori = data["kategori"]
        if not isinstance(kategori, str) or not kategori.strip():
            return "kategori boş olmayan bir metin olmalı"
        if len(kategori) > 50:
            return "kategori en fazla 50 karakter olabilir"

    if "stok" in alanlar:
        stok = data["stok"]
        if (not isinstance(stok, int)
                or isinstance(stok, bool)
                or stok < 0):
            return "stok 0 veya daha büyük bir tam sayı olmalı"

    if "fiyat" in alanlar:
        fiyat = data["fiyat"]
        if (not isinstance(fiyat, (int, float))
                or isinstance(fiyat, bool)
                or not math.isfinite(fiyat)
                or fiyat <= 0):
            return "fiyat 0'dan büyük bir sayı olmalı"

    return None


@app.route("/urunler", methods=["GET"])
def listele():
    aranan = request.args.get("q")
    urunler = crud.urun_listele(aranan)
    return jsonify([urun.model_dump() for urun in urunler])


@app.route("/urunler/<int:urun_id>", methods=["GET"])
def belirli_urun_getir(urun_id):
    urun = crud.urun_getir(urun_id)
    return jsonify(urun.model_dump())


@app.route("/urunler", methods=["POST"])
def urun_ekle():
    data = request.get_json(silent=True)
    hata = dogrula(data, ["ad", "kategori", "stok", "fiyat"])
    if hata:
        return jsonify(hata=hata), 400
    urun = crud.urun_ekle(data)
    return jsonify(urun.model_dump()), 201


@app.route("/urunler/<int:urun_id>", methods=["PUT"])
def urun_guncelle(urun_id):
    data = request.get_json(silent=True)
    hata = dogrula(data, ["stok", "fiyat"])
    if hata:
        return jsonify(hata=hata), 400
    urun = crud.urun_guncelle(urun_id, data["stok"], data["fiyat"])
    return jsonify(urun.model_dump())


@app.route("/urunler/<int:urun_id>", methods=["DELETE"])
def urun_sil(urun_id):
    crud.urun_sil(urun_id)
    return jsonify(mesaj=f"{urun_id} numaralı ürün silindi")


@app.route("/rapor/kritik", methods=["GET"])
def kritik_rapor():
    urunler = crud.kritik_stok_raporu()
    return jsonify([urun.model_dump() for urun in urunler])


@app.route("/rapor/toplam", methods=["GET"])
def total_rapor():
    toplam = crud.toplam_deger()
    return jsonify(toplam=toplam,
                   mesaj=f"Toplam envanter değeri: {toplam:.2f} TL")


if __name__ == "__main__":
    app.run(debug=True)
