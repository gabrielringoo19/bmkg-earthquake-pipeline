ALTER TABLE mart.gempa ADD COLUMN provinsi VARCHAR(50);

UPDATE mart.gempa
SET provinsi =
    CASE
        WHEN wilayah LIKE '%-%' THEN SPLIT_PART(wilayah, '-', -1)
        ELSE NULL
    END;
