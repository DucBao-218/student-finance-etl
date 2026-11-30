USE finance_source;
-- Text fields intentionally preserve dirty input for the ETL exercise.
CREATE TABLE IF NOT EXISTS payments_source (
    payment_id VARCHAR(40) PRIMARY KEY,
    student_code VARCHAR(80),
    amount VARCHAR(80),
    payment_date VARCHAR(80),
    updated_at VARCHAR(80)
) ENGINE=InnoDB;
