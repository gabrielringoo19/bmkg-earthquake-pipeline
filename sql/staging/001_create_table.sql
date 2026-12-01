CREATE SCHEMA staging;

CREATE TABLE staging.gempa(
    Tanggal DATE,
    Jam TIME,
    DateTime TIMESTAMPTZ,
    Coordinates VARCHAR(50),
    Lintang VARCHAR(50),
    Bujur VARCHAR(50),
    Magnitude FLOAT,
    Kedalaman VARCHAR(50),
    Wilayah VARCHAR(100),
    Potensi VARCHAR(50),
    diambil_pada TIMESTAMPTZ DEFAULT NOW()
);