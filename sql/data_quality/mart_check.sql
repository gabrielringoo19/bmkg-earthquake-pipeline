SELECT COUNT(*) AS jumlah_null
FROM mart.gempa
WHERE datetime IS NULL
   OR coordinates IS NULL
   OR magnitude IS NULL
   OR wilayah IS NULL;

SELECT COUNT(*) AS jumlah_dobel
FROM (
    SELECT datetime, coordinates
    FROM mart.gempa
    GROUP BY datetime, coordinates
    HAVING COUNT(*) > 1
) AS dobel;

SELECT COUNT(*) AS jumlah_magnitude_aneh
FROM mart.gempa
WHERE magnitude < 5
   OR magnitude > 10;
