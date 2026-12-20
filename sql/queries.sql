-- Q1 (Analyst, SDG 11.6.2): mean PM2.5 per district vs the WHO 2021 annual guideline (5 ug/m3); districts with >=3 stations only
SELECT d.name AS district, COUNT(DISTINCT st.station_id) AS n_stations, ROUND(AVG(m.value),1) AS mean_pm25, ROUND(AVG(m.value)/5.0,1) AS x_who_annual
FROM measurement m JOIN sensor s USING(sensor_id) JOIN station st USING(station_id)
JOIN neighborhood n USING(neighborhood_id) JOIN district d USING(district_id)
WHERE s.pollutant_id=1 AND m.quality_flag='valid'
GROUP BY d.district_id HAVING COUNT(DISTINCT st.station_id)>=3
ORDER BY mean_pm25 DESC LIMIT 5;
-- Q2 (SDG 11.6.2, population-weighted exposure): population-weighted mean PM2.5 over neighbourhoods with data,
--     and the share of Ankara's population (TUIK ADNKS 2025) living in those neighbourhoods
SELECT ROUND(SUM(nb_mean*pop)/SUM(pop),2) AS pop_weighted_pm25,
       ROUND(100.0*SUM(pop)/(SELECT SUM(population) FROM district),1) AS pct_population_covered FROM (
 SELECT n.neighborhood_id, n.population AS pop, AVG(m.value) AS nb_mean
 FROM measurement m JOIN sensor s USING(sensor_id) JOIN station st USING(station_id)
 JOIN neighborhood n USING(neighborhood_id)
 WHERE s.pollutant_id=1 AND m.quality_flag='valid' GROUP BY n.neighborhood_id);
-- Q3 (Municipal officer): open severe alerts with location, highest first
SELECT a.alert_id, st.name AS station, d.name AS district, p.code, m.value, a.created_at
FROM alert a JOIN measurement m USING(measurement_id) JOIN sensor s USING(sensor_id)
JOIN pollutant p USING(pollutant_id) JOIN station st USING(station_id)
JOIN neighborhood n USING(neighborhood_id) JOIN district d USING(district_id)
WHERE a.level='severe' AND a.status='open' ORDER BY m.value DESC LIMIT 5;
-- Q4 (Researcher): low-cost vs official PM2.5 in the SAME neighbourhood (paired comparison, calibration need)
SELECT COUNT(*) AS n_neighborhoods, ROUND(AVG(lc),1) AS lowcost_mean, ROUND(AVG(off),1) AS official_mean,
       ROUND(AVG(lc-off),1) AS mean_bias, ROUND(100.0*AVG((lc-off)/off),1) AS bias_pct FROM (
 SELECT n.neighborhood_id,
        AVG(CASE WHEN st.station_type='lowcost'  THEN m.value END) AS lc,
        AVG(CASE WHEN st.station_type='official' THEN m.value END) AS off
 FROM measurement m JOIN sensor s USING(sensor_id) JOIN station st USING(station_id)
 JOIN neighborhood n USING(neighborhood_id)
 WHERE s.pollutant_id=1 AND m.quality_flag='valid' GROUP BY n.neighborhood_id)
WHERE lc IS NOT NULL AND off IS NOT NULL;
-- Q5 (Analyst): PM2.5 by land-use type
SELECT n.land_use, COUNT(*) AS n_obs, ROUND(AVG(m.value),1) AS mean_pm25
FROM measurement m JOIN sensor s USING(sensor_id) JOIN station st USING(station_id)
JOIN neighborhood n USING(neighborhood_id)
WHERE s.pollutant_id=1 AND m.quality_flag='valid' GROUP BY n.land_use ORDER BY mean_pm25 DESC;
-- Q6 (Citizen reports vs sensors): neighbourhoods with >=3 verified reports but no active station (coverage gaps)
SELECT n.name, d.name AS district, COUNT(r.report_id) AS verified_reports
FROM citizen_report r JOIN neighborhood n USING(neighborhood_id) JOIN district d USING(district_id)
WHERE r.status='verified' AND n.neighborhood_id NOT IN
 (SELECT neighborhood_id FROM station WHERE status='active')
GROUP BY n.neighborhood_id HAVING COUNT(*)>=3 ORDER BY verified_reports DESC, n.name LIMIT 5;
-- Q7 (Maintenance): active sensors whose last calibration is more than 180 days before the latest measurement date
SELECT COUNT(*) AS overdue_sensors FROM sensor
WHERE status='active' AND julianday((SELECT MAX(date(measured_at)) FROM measurement))-julianday(last_calibration)>180;
