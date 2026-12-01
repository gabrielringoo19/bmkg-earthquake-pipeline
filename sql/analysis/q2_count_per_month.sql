SELECT
    DATE_TRUNC('month', datetime) AS bulan,
    COUNT(*) AS jumlah_gempa
FROM mart.gempa
GROUP BY bulan
ORDER BY bulan;
