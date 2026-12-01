SELECT
    COUNT(*) AS jumlah_potensi_tsunami
FROM mart.gempa
WHERE potensi ILIKE 'berpotensi tsunami%';
