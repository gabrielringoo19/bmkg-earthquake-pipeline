INSERT INTO mart.gempa (
    datetime, coordinates, lintang, bujur, magnitude, wilayah, potensi, provinsi
)
SELECT
    datetime,
    coordinates,
    lintang,
    bujur,
    magnitude,
    wilayah,
    potensi,
    CASE
        WHEN wilayah LIKE '%-%' THEN SPLIT_PART(wilayah, '-', -1)
        ELSE NULL
    END
FROM staging.gempa
ON CONFLICT (datetime, coordinates) DO NOTHING;
