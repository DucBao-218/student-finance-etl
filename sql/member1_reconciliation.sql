-- Run against integration_target after a successful ETL run. Read-only queries.
USE integration_target;

-- Each business key must occur exactly once.
SELECT student_code, COUNT(*) AS copies FROM students GROUP BY student_code HAVING COUNT(*) > 1;
SELECT payment_id, COUNT(*) AS copies FROM payments GROUP BY payment_id HAVING COUNT(*) > 1;

-- LEFT JOIN includes students with no valid payment, with count/total equal to zero.
SELECT s.student_code, s.full_name, COUNT(p.payment_id) AS payment_count,
       COALESCE(SUM(p.amount), 0) AS total_amount
FROM students AS s
LEFT JOIN payments AS p ON p.student_code = s.student_code
GROUP BY s.student_code, s.full_name
ORDER BY s.student_code;

-- No payment may be orphaned.
SELECT p.payment_id FROM payments AS p
LEFT JOIN students AS s ON s.student_code = p.student_code
WHERE s.student_code IS NULL;

SELECT COUNT(*) AS payment_count, COALESCE(SUM(amount), 0) AS total_amount FROM payments;

-- Rejections by run/source/reason; a rerun legitimately adds audit history.
SELECT run_id, source, error_code, COUNT(*) AS rejected_rows
FROM etl_rejections
GROUP BY run_id, source, error_code
ORDER BY run_id, source, error_code;
