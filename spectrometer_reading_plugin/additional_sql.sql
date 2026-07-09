CREATE TABLE IF NOT EXISTS as7343_spectrum_readings (
    experiment               TEXT NOT NULL,
    pioreactor_unit          TEXT NOT NULL,
    timestamp                TEXT NOT NULL,
    reading                  REAL,
    band                     INT
);


CREATE VIEW IF NOT EXISTS as7343_spectrum_readings_405 AS
  SELECT * FROM as7343_spectrum_readings WHERE band=405;

CREATE VIEW IF NOT EXISTS as7343_spectrum_readings_425 AS
  SELECT * FROM as7343_spectrum_readings WHERE band=425;

CREATE VIEW IF NOT EXISTS as7343_spectrum_readings_450 AS
  SELECT * FROM as7343_spectrum_readings WHERE band=450;

CREATE VIEW IF NOT EXISTS as7343_spectrum_readings_475 AS
  SELECT * FROM as7343_spectrum_readings WHERE band=475;

CREATE VIEW IF NOT EXISTS as7343_spectrum_readings_515 AS
  SELECT * FROM as7343_spectrum_readings WHERE band=515;

CREATE VIEW IF NOT EXISTS as7343_spectrum_readings_555 AS
  SELECT * FROM as7343_spectrum_readings WHERE band=555;

CREATE VIEW IF NOT EXISTS as7343_spectrum_readings_550 AS
  SELECT * FROM as7343_spectrum_readings WHERE band=550;

CREATE VIEW IF NOT EXISTS as7343_spectrum_readings_600 AS
  SELECT * FROM as7343_spectrum_readings WHERE band=600;

CREATE VIEW IF NOT EXISTS as7343_spectrum_readings_640 AS
  SELECT * FROM as7343_spectrum_readings WHERE band=640;

CREATE VIEW IF NOT EXISTS as7343_spectrum_readings_690 AS
  SELECT * FROM as7343_spectrum_readings WHERE band=690;

CREATE VIEW IF NOT EXISTS as7343_spectrum_readings_745 AS
  SELECT * FROM as7343_spectrum_readings WHERE band=745;

CREATE VIEW IF NOT EXISTS as7343_spectrum_readings_855 AS
  SELECT * FROM as7343_spectrum_readings WHERE band=855;
