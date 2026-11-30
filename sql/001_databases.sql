CREATE DATABASE IF NOT EXISTS finance_source CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS integration_target CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'etl_reader'@'%' IDENTIFIED BY 'reader_demo';
CREATE USER IF NOT EXISTS 'etl_writer'@'%' IDENTIFIED BY 'writer_demo';
GRANT SELECT ON finance_source.* TO 'etl_reader'@'%';
GRANT ALL PRIVILEGES ON integration_target.* TO 'etl_writer'@'%';
