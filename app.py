import logging

from flask import Flask, jsonify
from pydantic import ValidationError

from crud.ortak import UrunBulunamadi, VeritabaniHatasi, KayitCakismasi, KategoriBulunamadi
from routes import urunler, raporlar, kategoriler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    handlers=[logging.StreamHandler(),
              logging.FileHandler("app.log", encoding="utf-8")],
)

app = Flask(__name__)
app.json.ensure_ascii = False


@app.errorhandler(ValidationError)
def gecersiz_veri(e):
    ilk = e.errors()[0]
    alan = ".".join(str(parca) for parca in ilk["loc"])
    return jsonify(hata=f"Geçersiz değer ({alan}): {ilk['msg']}"), 400


@app.errorhandler(KayitCakismasi)
def kayit_cakismasi(e):
    return jsonify(hata=str(e)), 409


@app.errorhandler(UrunBulunamadi)
def urun_bulunamadi(e):
    return jsonify(hata=str(e)), 404


@app.errorhandler(KategoriBulunamadi)
def kategori_bulunamadi(e):
    return jsonify(hata=str(e)), 404


@app.errorhandler(VeritabaniHatasi)
def veritabani_hatasi(e):
    return jsonify(hata=str(e)), 503


app.register_blueprint(urunler.bp)
app.register_blueprint(kategoriler.bp)
app.register_blueprint(raporlar.bp)

if __name__ == "__main__":
    app.run(debug=True)
