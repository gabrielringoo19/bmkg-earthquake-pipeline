SELECT *
FROM mart.gempa
WHERE DATE_TRUNC('month', datetime) = DATE_TRUNC('month', CURRENT_DATE)
ORDER BY magnitude DESC
LIMIT 1;
