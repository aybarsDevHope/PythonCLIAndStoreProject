CREATE TABLE kategoriler (
    id  SERIAL PRIMARY KEY,
    ad  VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE envanter (
    id           SERIAL PRIMARY KEY,
    ad           VARCHAR(100) NOT NULL,
    stok         INTEGER NOT NULL CHECK (stok >= 0),
    fiyat        NUMERIC(10, 2) NOT NULL CHECK (fiyat > 0),
    kategori_id  INTEGER REFERENCES kategoriler(id)
);
