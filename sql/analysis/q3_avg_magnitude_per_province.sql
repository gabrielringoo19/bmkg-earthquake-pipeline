SELECT
    provinsi,
    ROUND(AVG(magnitude)::numeric, 2) AS rata_rata_magnitudo
FROM mart.gempa
GROUP BY provinsi
ORDER BY rata_rata_magnitudo DESC;
