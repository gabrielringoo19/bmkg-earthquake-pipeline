CREATE SCHEMA mart;

CREATE TABLE mart.gempa (
    datetime     TIMESTAMPTZ,
    coordinates  VARCHAR(50),
    lintang      VARCHAR(50),
    bujur        VARCHAR(50),
    magnitude    FLOAT,
    wilayah      VARCHAR(100),
    potensi      VARCHAR(50),
    UNIQUE (datetime, coordinates)
);
