-- Only mounted by compose.member1.yaml. Not part of normal demo initialization.
CREATE DATABASE IF NOT EXISTS member1_control;
CREATE TABLE IF NOT EXISTS member1_control.environment_marker (
    marker_id INTEGER PRIMARY KEY,
    label VARCHAR(80) NOT NULL
) ENGINE=InnoDB;
INSERT INTO member1_control.environment_marker VALUES (1, 'B24DCCC033-Bao-sandbox');
