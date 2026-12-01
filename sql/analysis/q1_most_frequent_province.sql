SELECT
    provinsi,
    COUNT(*) AS jumlah_gempa
FROM mart.gempa
GROUP BY provinsi
ORDER BY jumlah_gempa DESC;
