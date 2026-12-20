-- Ankara Air Quality Monitoring Database (portable SQL; PostGIS notes at bottom)
PRAGMA foreign_keys = ON;
CREATE TABLE district (
  district_id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE,
  population INTEGER, area_km2 REAL, centroid_lat REAL, centroid_lon REAL);
CREATE TABLE neighborhood (
  neighborhood_id INTEGER PRIMARY KEY, district_id INTEGER NOT NULL REFERENCES district(district_id),
  name TEXT NOT NULL, population INTEGER, land_use TEXT CHECK (land_use IN ('residential','industrial','commercial','green','mixed')),
  centroid_lat REAL, centroid_lon REAL);
CREATE TABLE pollutant (
  pollutant_id INTEGER PRIMARY KEY, code TEXT NOT NULL UNIQUE, name TEXT, unit TEXT,
  who_24h_limit REAL, who_annual_limit REAL);
CREATE TABLE station (
  station_id INTEGER PRIMARY KEY, name TEXT NOT NULL,
  neighborhood_id INTEGER NOT NULL REFERENCES neighborhood(neighborhood_id),
  station_type TEXT NOT NULL CHECK (station_type IN ('official','lowcost')),
  lat REAL NOT NULL, lon REAL NOT NULL, install_date DATE,
  status TEXT CHECK (status IN ('active','maintenance','offline')));
CREATE TABLE sensor (
  sensor_id INTEGER PRIMARY KEY, station_id INTEGER NOT NULL REFERENCES station(station_id),
  pollutant_id INTEGER NOT NULL REFERENCES pollutant(pollutant_id),
  model TEXT, last_calibration DATE, status TEXT CHECK (status IN ('active','faulty','retired')));
CREATE TABLE measurement (
  measurement_id INTEGER PRIMARY KEY, sensor_id INTEGER NOT NULL REFERENCES sensor(sensor_id),
  measured_at TIMESTAMP NOT NULL, value REAL NOT NULL,
  quality_flag TEXT CHECK (quality_flag IN ('valid','suspect','invalid')));
CREATE TABLE alert (
  alert_id INTEGER PRIMARY KEY, measurement_id INTEGER NOT NULL REFERENCES measurement(measurement_id),
  level TEXT CHECK (level IN ('warning','severe')), created_at TIMESTAMP, resolved_at TIMESTAMP,
  status TEXT CHECK (status IN ('open','acknowledged','resolved')));
CREATE TABLE app_user (
  user_id INTEGER PRIMARY KEY, pseudonym TEXT NOT NULL UNIQUE,
  role TEXT CHECK (role IN ('citizen','analyst','municipal_officer','researcher')),
  consent_given INTEGER NOT NULL DEFAULT 0, consent_date DATE);
CREATE TABLE citizen_report (
  report_id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES app_user(user_id),
  neighborhood_id INTEGER NOT NULL REFERENCES neighborhood(neighborhood_id),
  lat REAL, lon REAL, reported_at TIMESTAMP,
  category TEXT CHECK (category IN ('smoke','odour','dust','traffic','burning_waste','other')),
  status TEXT CHECK (status IN ('new','verified','dismissed')));
CREATE INDEX idx_meas_sensor_time ON measurement(sensor_id, measured_at);
CREATE INDEX idx_station_nb ON station(neighborhood_id);
-- PostGIS: ALTER TABLE station ADD COLUMN geom geometry(Point,4326);
--          UPDATE station SET geom = ST_SetSRID(ST_MakePoint(lon,lat),4326); CREATE INDEX ON station USING GIST(geom);
