SELECT
CASE
	WHEN MAX(diambil_pada) < NOW() - INTERVAL '2 hours' THEN 1
	ELSE 0
END AS data_staging
FROM staging.gempa;