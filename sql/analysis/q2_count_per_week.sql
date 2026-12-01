SELECT
    DATE_TRUNC('week', datetime) AS minggu,
    COUNT(*) AS jumlah_gempa
FROM mart.gempa
GROUP BY minggu
ORDER BY minggu;
