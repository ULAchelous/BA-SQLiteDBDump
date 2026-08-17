PRAGMA key = "x'<RAW_KEY_HEX>'";
PRAGMA cipher_page_size = 4096;
PRAGMA kdf_iter = 256000;
PRAGMA cipher_hmac_algorithm = HMAC_SHA512;
PRAGMA cipher_kdf_algorithm = PBKDF2_HMAC_SHA512;

SELECT count(*) AS table_count FROM sqlite_master WHERE type='table';
ATTACH DATABASE 'ExcelDB_decrypted.db' AS dec KEY '';
.output _copy_tables.sql
SELECT 'CREATE TABLE dec.' || name || ' AS SELECT * FROM main.' || name || ';'
FROM sqlite_master
WHERE type='table'
ORDER BY name;
.output
.read D:/BA_RESOURCE/_copy_tables.sql
SELECT
  (SELECT count(*) FROM main.sqlite_master WHERE type='table') AS source_tables,
  (SELECT count(*) FROM dec.sqlite_master  WHERE type='table') AS copied_tables;
.output D:/BA_RESOURCE/_copy_indexes.sql
SELECT replace(replace(sql, ' ON ', ' ON dec.'), 'INDEX ', 'INDEX dec_')
FROM sqlite_master
WHERE type='index' AND sql IS NOT NULL;
.output
.read D:/BA_RESOURCE/_copy_indexes.sql
SELECT type, count(*) AS cnt
FROM dec.sqlite_master
GROUP BY type;
DETACH DATABASE dec;