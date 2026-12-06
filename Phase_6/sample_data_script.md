
BEGIN;
INSERT INTO Country (country_name, country_code) VALUES
    ('Pakistan', 'PK'),
    ('India', 'IN'),
    ('Bangladesh', 'BD'),
    ('Nepal', 'NP'),
    ('China', 'CN'),
    ('Thailand', 'TH'),
    ('Indonesia', 'ID'),
    ('Singapore', 'SG'),
    ('United Kingdom', 'GB'),
    ('France', 'FR'),
    ('Germany', 'DE'),
    ('Italy', 'IT'),
    ('Spain', 'ES'),
    ('United States', 'US'),
    ('Canada', 'CA'),
    ('Mexico', 'MX'),
    ('Brazil', 'BR'),
    ('Egypt', 'EG'),
    ('Kenya', 'KE'),
    ('South Africa', 'ZA'),
    ('United Arab Emirates', 'AE'),
    ('Saudi Arabia', 'SA'),
    ('Turkey', 'TR'),
    ('Iran', 'IR'),
    ('South Korea', 'KR'),
    ('Japan', 'JP'),
    ('Australia', 'AU'),
    ('New Zealand', 'NZ'),
    ('Sri Lanka', 'LK'),
    ('Afghanistan', 'AF')
ON CONFLICT (country_code) DO NOTHING;

WITH city_seed(country_code, city_name, latitude, longitude) AS (
    VALUES
        ('PK', 'Lahore',          31.5204,   74.3587),
        ('PK', 'Karachi',         24.8607,   67.0011),
        ('PK', 'Islamabad',       33.6844,   73.0479),
        ('PK', 'Rawalpindi',      33.5651,   73.0169),
        ('PK', 'Faisalabad',     31.4504,   73.1350),
        ('PK', 'Peshawar',        34.0151,   71.5249),
        ('PK', 'Quetta',          30.1798,   66.9750),
        ('PK', 'Multan',          30.1575,   71.5249),
        ('PK', 'Gujranwala',      32.1877,   74.1945),
        ('PK', 'Sialkot',         32.4945,   74.5229),
        ('IN', 'Delhi',           28.6139,   77.2090),
        ('IN', 'Mumbai',          19.0760,   72.8777),
        ('IN', 'Kolkata',         22.5726,   88.3639),
        ('BD', 'Dhaka',           23.8103,   90.4125),
        ('NP', 'Kathmandu',       27.7172,   85.3240),
        ('CN', 'Beijing',         39.9042,  116.4074),
        ('CN', 'Shanghai',        31.2304,  121.4737),
        ('TH', 'Bangkok',         13.7563,  100.5018),
        ('ID', 'Jakarta',         -6.2088,  106.8456),
        ('SG', 'Singapore',        1.3521,  103.8198),
        ('GB', 'London',          51.5072,   -0.1276),
        ('FR', 'Paris',           48.8566,    2.3522),
        ('DE', 'Berlin',          52.5200,   13.4050),
        ('IT', 'Rome',            41.9028,   12.4964),
        ('ES', 'Madrid',          40.4168,   -3.7038),
        ('US', 'New York',        40.7128,  -74.0060),
        ('US', 'Los Angeles',     34.0522, -118.2437),
        ('US', 'Chicago',         41.8781,  -87.6298),
        ('CA', 'Toronto',         43.6532,  -79.3832),
        ('CA', 'Vancouver',       49.2827, -123.1207),
        ('MX', 'Mexico City',     19.4326,  -99.1332),
        ('BR', 'Sao Paulo',      -23.5505,  -46.6333),
        ('EG', 'Cairo',           30.0444,   31.2357),
        ('KE', 'Nairobi',         -1.2921,   36.8219),
        ('ZA', 'Johannesburg',   -26.2041,   28.0473),
        ('AE', 'Dubai',           25.2048,   55.2708),
        ('SA', 'Riyadh',          24.7136,   46.6753),
        ('TR', 'Istanbul',        41.0082,   28.9784),
        ('IR', 'Tehran',          35.6892,   51.3890),
        ('KR', 'Seoul',           37.5665,  126.9780),
        ('JP', 'Tokyo',           35.6762,  139.6503),
        ('AU', 'Sydney',         -33.8688,  151.2093),
        ('NZ', 'Auckland',       -36.8509,  174.7645),
        ('LK', 'Colombo',          6.9271,   79.8612),
        ('AF', 'Kabul',           34.5553,   69.2075)
)
INSERT INTO City (country_id, city_name, latitude, longitude)
SELECT co.country_id, cs.city_name, cs.latitude, cs.longitude
FROM city_seed cs
JOIN Country co ON co.country_code = cs.country_code
ON CONFLICT (country_id, city_name) DO NOTHING;

INSERT INTO MonitoringLocation
    (city_id, location_name, latitude, longitude)
SELECT
    c.city_id,
    station.location_name,
    ROUND((c.latitude + station.lat_offset)::numeric, 6),
    ROUND((c.longitude + station.lon_offset)::numeric, 6)
FROM City c
CROSS JOIN (VALUES
    ('Downtown Monitoring Station',  0.012500::numeric,  0.010500::numeric),
    ('Industrial Zone Monitoring Station', -0.014000::numeric, -0.016000::numeric)
) AS station(location_name, lat_offset, lon_offset)
WHERE c.city_name IN (
    'Lahore', 'Karachi', 'Islamabad', 'Rawalpindi', 'Faisalabad',
    'Peshawar', 'Quetta', 'Multan', 'Gujranwala', 'Sialkot',
    'Delhi', 'Mumbai', 'Kolkata', 'Dhaka', 'Kathmandu', 'Beijing',
    'Shanghai', 'Bangkok', 'Jakarta', 'Singapore', 'London', 'Paris',
    'Berlin', 'Rome', 'Madrid', 'New York', 'Los Angeles', 'Chicago',
    'Toronto', 'Vancouver', 'Mexico City', 'Sao Paulo', 'Cairo',
    'Nairobi', 'Johannesburg', 'Dubai', 'Riyadh', 'Istanbul', 'Tehran',
    'Seoul', 'Tokyo', 'Sydney', 'Auckland', 'Colombo', 'Kabul'
)
ON CONFLICT (city_id, location_name) DO NOTHING;


INSERT INTO Source (source_name, source_type, source_url) VALUES
    ('Open-Meteo Air Quality API', 'API', 'https://air-quality-api.open-meteo.com/'),
    ('OpenAQ API', 'API', 'https://openaq.org/'),
    ('World Air Quality Index API', 'API', 'https://aqicn.org/api/'),
    ('AirNow API', 'API', 'https://docs.airnowapi.org/')
ON CONFLICT (source_name) DO NOTHING;


INSERT INTO Pollutant (pollutant_name, measurement_unit) VALUES
    ('PM2.5', 'µg/m³'),
    ('PM10',  'µg/m³'),
    ('CO',    'mg/m³'),
    ('NO2',   'µg/m³'),
    ('SO2',   'µg/m³'),
    ('O3',    'µg/m³')
ON CONFLICT (pollutant_name) DO NOTHING;



WITH name_lists AS (
    SELECT
        ARRAY['Ayesha','Mohammad','Fatima','Ali','Sara',
              'Ahmed','Hira','Usman','Zainab','Hamza']::text[] AS first_names,
        ARRAY['Khan','Malik','Ahmed','Sheikh','Hussain']::text[] AS last_names
), generated_users AS (
    SELECT gs.n,
           nl.first_names[((gs.n - 1) % 10) + 1] AS first_name,
           nl.last_names[((gs.n - 1) / 10) + 1] AS last_name
    FROM generate_series(1, 50) AS gs(n)
    CROSS JOIN name_lists nl
)
INSERT INTO app_user (full_name, email, password_hash, created_at)
SELECT
    first_name || ' ' || last_name,
    'user' || LPAD(n::text, 3, '0') || '@example.com',
    'SAMPLE_HASH_REPLACE_BEFORE_AUTHENTICATION',
    CURRENT_TIMESTAMP - make_interval(days => n)
FROM generated_users
ON CONFLICT (email) DO NOTHING;


INSERT INTO AirQualityRecord
    (location_id, source_id, record_date, aqi_value, aqi_category)
SELECT
    ml.location_id,
    src.source_id,
    (CURRENT_DATE - day_series.day_offset)::date,
    aqi.sample_aqi,
    CASE
        WHEN aqi.sample_aqi <= 50  THEN 'Good'
        WHEN aqi.sample_aqi <= 100 THEN 'Moderate'
        WHEN aqi.sample_aqi <= 150 THEN 'Unhealthy for Sensitive Groups'
        WHEN aqi.sample_aqi <= 200 THEN 'Unhealthy'
        WHEN aqi.sample_aqi <= 300 THEN 'Very Unhealthy'
        ELSE 'Hazardous'
    END
FROM MonitoringLocation ml
JOIN City c ON c.city_id = ml.city_id
CROSS JOIN generate_series(0, 29) AS day_series(day_offset)
CROSS JOIN LATERAL (
    SELECT ROUND((
        65
        + MOD(ABS(HASHTEXT(c.city_name)::bigint), 75)
        + MOD((day_series.day_offset * 7 + ml.location_id * 3), 35)
        + MOD(ml.location_id, 10) / 10.0
    )::numeric, 2) AS sample_aqi
) AS aqi
JOIN Source src
  ON src.source_name = CASE MOD(ml.location_id, 4)
        WHEN 0 THEN 'Open-Meteo Air Quality API'
        WHEN 1 THEN 'OpenAQ API'
        WHEN 2 THEN 'World Air Quality Index API'
        ELSE 'AirNow API'
     END
ON CONFLICT (location_id, record_date) DO NOTHING;




INSERT INTO PollutantReading (record_id, pollutant_id, concentration)
SELECT
    aq.record_id,
    p.pollutant_id,
    ROUND((
        CASE p.pollutant_name
            WHEN 'PM2.5' THEN aq.aqi_value * 0.42 + MOD(aq.record_id, 9)
            WHEN 'PM10'  THEN aq.aqi_value * 0.90 + MOD(aq.record_id, 25)
            WHEN 'CO'    THEN 0.15 + aq.aqi_value * 0.006 + MOD(aq.record_id, 5) * 0.02
            WHEN 'NO2'   THEN 3.00 + aq.aqi_value * 0.25 + MOD(aq.record_id, 7)
            WHEN 'SO2'   THEN 1.00 + aq.aqi_value * 0.08 + MOD(aq.record_id, 4)
            WHEN 'O3'    THEN 8.00 + aq.aqi_value * 0.35 + MOD(aq.record_id, 11)
        END
    )::numeric, 4)
FROM AirQualityRecord aq
CROSS JOIN Pollutant p
ON CONFLICT (record_id, pollutant_id) DO NOTHING;



INSERT INTO AQIForecast
    (city_id, source_id, target_date, retrieved_at,
     predicted_aqi, predicted_category)
SELECT
    c.city_id,
    src.source_id,
    (CURRENT_DATE + forecast_days.day_ahead)::date,
    (((CURRENT_DATE + forecast_days.day_ahead - 3)
       + TIME '09:00:00') AT TIME ZONE 'Asia/Karachi'),
    forecast_value.predicted_aqi,
    CASE
        WHEN forecast_value.predicted_aqi <= 50  THEN 'Good'
        WHEN forecast_value.predicted_aqi <= 100 THEN 'Moderate'
        WHEN forecast_value.predicted_aqi <= 150 THEN 'Unhealthy for Sensitive Groups'
        WHEN forecast_value.predicted_aqi <= 200 THEN 'Unhealthy'
        WHEN forecast_value.predicted_aqi <= 300 THEN 'Very Unhealthy'
        ELSE 'Hazardous'
    END
FROM City c
CROSS JOIN generate_series(3, 32) AS forecast_days(day_ahead)
CROSS JOIN LATERAL (
    SELECT ROUND((
        65
        + MOD(ABS(HASHTEXT(c.city_name)::bigint), 75)
        + MOD((forecast_days.day_ahead * 11 + c.city_id * 5), 30)
    )::numeric, 2) AS predicted_aqi
) AS forecast_value
JOIN Source src
  ON src.source_name = CASE MOD(c.city_id, 4)
        WHEN 0 THEN 'Open-Meteo Air Quality API'
        WHEN 1 THEN 'OpenAQ API'
        WHEN 2 THEN 'World Air Quality Index API'
        ELSE 'AirNow API'
     END
ON CONFLICT (city_id, target_date) DO NOTHING;



WITH ranked_users AS (
    SELECT user_id,
           ROW_NUMBER() OVER (ORDER BY email) AS rn
    FROM app_user
    WHERE email LIKE 'user___@example.com'
), ranked_cities AS (
    SELECT city_id,
           ROW_NUMBER() OVER (ORDER BY city_name, city_id) AS rn
    FROM City
)
INSERT INTO AlertRule
    (user_id, city_id, threshold_aqi, is_active, created_at)
SELECT
    u.user_id,
    c.city_id,
    (50 + MOD(u.rn - 1, 11))::numeric(6,2),
    TRUE,
    CURRENT_TIMESTAMP - make_interval(days => (u.rn::integer % 30))
FROM ranked_users u
JOIN ranked_cities c
  ON c.rn = ((u.rn - 1) % 45) + 1
ON CONFLICT (user_id, city_id)
DO UPDATE SET
    threshold_aqi = EXCLUDED.threshold_aqi,
    is_active = EXCLUDED.is_active;



WITH eligible_alerts AS (
    SELECT
        r.rule_id,
        aq.record_id,
        aq.record_date,
        ROW_NUMBER() OVER (
            PARTITION BY r.rule_id
            ORDER BY aq.record_date DESC, aq.record_id
        ) AS rule_record_rank
    FROM AlertRule r
    JOIN MonitoringLocation ml
      ON ml.city_id = r.city_id
    JOIN AirQualityRecord aq
      ON aq.location_id = ml.location_id
    WHERE r.is_active = TRUE
      AND aq.aqi_value > r.threshold_aqi
), selected_alerts AS (
    SELECT rule_id, record_id, record_date, rule_record_rank
    FROM eligible_alerts
    WHERE rule_record_rank <= 12
)
INSERT INTO PollutionAlert (rule_id, record_id, generated_at, is_read)
SELECT
    rule_id,
    record_id,
    ((record_date + TIME '18:00:00') AT TIME ZONE 'Asia/Karachi'),
    (rule_record_rank % 4 = 0)
FROM selected_alerts
ON CONFLICT (rule_id, record_id) DO NOTHING;

COMMIT;



SELECT 'Country' AS table_name, COUNT(*) AS row_count FROM Country
UNION ALL SELECT 'City', COUNT(*) FROM City
UNION ALL SELECT 'MonitoringLocation', COUNT(*) FROM MonitoringLocation
UNION ALL SELECT 'Source', COUNT(*) FROM Source
UNION ALL SELECT 'AirQualityRecord', COUNT(*) FROM AirQualityRecord
UNION ALL SELECT 'Pollutant', COUNT(*) FROM Pollutant
UNION ALL SELECT 'PollutantReading', COUNT(*) FROM PollutantReading
UNION ALL SELECT 'AQIForecast', COUNT(*) FROM AQIForecast
UNION ALL SELECT 'app_user', COUNT(*) FROM app_user
UNION ALL SELECT 'AlertRule', COUNT(*) FROM AlertRule
UNION ALL SELECT 'PollutionAlert', COUNT(*) FROM PollutionAlert
ORDER BY table_name;

-- Check that all generated alerts connect to a rule and an AQI record
-- from the same city, and that the AQI actually exceeds the threshold.
SELECT COUNT(*) AS invalid_alert_count
FROM PollutionAlert pa
JOIN AlertRule ar ON ar.rule_id = pa.rule_id
JOIN AirQualityRecord aq ON aq.record_id = pa.record_id
JOIN MonitoringLocation ml ON ml.location_id = aq.location_id
WHERE ml.city_id <> ar.city_id
   OR aq.aqi_value <= ar.threshold_aqi;




