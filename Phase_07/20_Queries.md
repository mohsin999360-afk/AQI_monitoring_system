# AirWatch Database: 20 SQL Queries



## Multi-table JOIN queries (Q01-Q07)

### Q01. AQI records by city and monitoring location

**Question:**

What AQI values were recorded in each city and monitoring location, and which data source supplied each record?

**SQL:**

```sql
SELECT
    c.city_name,
    ml.location_name,
    aq.record_date,
    aq.aqi_value,
    aq.aqi_category,
    s.source_name
FROM city AS c
JOIN monitoringlocation AS ml
    ON ml.city_id = c.city_id
JOIN airqualityrecord AS aq
    ON aq.location_id = ml.location_id
JOIN source AS s
    ON s.source_id = aq.source_id
ORDER BY c.city_name, aq.record_date DESC, ml.location_name;
```

**Result:**
![Query 1 Result](Query1.png)

**Full Output Table:** [Query1.md](csv_tables/Query1.md)


### Q02. Pollutant concentrations by city and date

**Question:**

What pollutant concentrations were recorded in each city on each date?

**SQL:**

```sql
SELECT
    c.city_name,
    aq.record_date,
    p.pollutant_name,
    pr.concentration,
    p.measurement_unit
FROM city AS c
JOIN monitoringlocation AS ml
    ON ml.city_id = c.city_id
JOIN airqualityrecord AS aq
    ON aq.location_id = ml.location_id
JOIN pollutantreading AS pr
    ON pr.record_id = aq.record_id
JOIN pollutant AS p
    ON p.pollutant_id = pr.pollutant_id
ORDER BY c.city_name, aq.record_date DESC, p.pollutant_name;
```

**Result:**
![Query 2 Result](Query2.png)

**Full Output Table:** [Query2.md](csv_tables/Query2.md)


### Q03. Pollution alert details

**Question:**

Which users received alerts, for which city, and what AQI record triggered each alert?

**SQL:**

```sql
SELECT
    pa.alert_id,
    u.full_name,
    c.city_name,
    ar.threshold_aqi,
    ml.location_name,
    aq.record_date,
    aq.aqi_value,
    pa.generated_at,
    pa.is_read
FROM pollutionalert AS pa
JOIN alertrule AS ar
    ON ar.rule_id = pa.rule_id
JOIN app_user AS u
    ON u.user_id = ar.user_id
JOIN city AS c
    ON c.city_id = ar.city_id
JOIN airqualityrecord AS aq
    ON aq.record_id = pa.record_id
JOIN monitoringlocation AS ml
    ON ml.location_id = aq.location_id
   AND ml.city_id = ar.city_id
WHERE aq.aqi_value > ar.threshold_aqi
ORDER BY pa.generated_at DESC, pa.alert_id;
```

**Result:**
![Query 3 Result](Query3.png)

**Full Output Table:** [Query3.md](csv_tables/Query3.md)


### Q04. Forecasts and their data sources

**Question:**

What AQI forecasts are stored for each city, and which source provided each forecast?

**SQL:**

```sql
SELECT
    c.city_name,
    f.target_date,
    f.predicted_aqi,
    f.predicted_category,
    f.retrieved_at,
    s.source_name
FROM aqiforecast AS f
JOIN city AS c
    ON c.city_id = f.city_id
JOIN source AS s
    ON s.source_id = f.source_id
ORDER BY c.city_name, f.target_date;
```

**Result:**
![Query 4 Result](Query4.png)

**Full Output Table:** [Query4.md](csv_tables/Query4.md)


### Q05. All users and their alert rules (LEFT OUTER JOIN)

**Question:**

Show every registered user and their alert rules, including users who have not created an alert rule.

**SQL:**

```sql
SELECT
    u.user_id,
    u.full_name,
    ar.rule_id,
    c.city_name,
    ar.threshold_aqi,
    ar.is_active
FROM app_user AS u
LEFT OUTER JOIN alertrule AS ar
    ON ar.user_id = u.user_id
LEFT OUTER JOIN city AS c
    ON c.city_id = ar.city_id
ORDER BY u.user_id, c.city_name;
```

**Result:**
![Query 5 Result](Query5.png)

**Full Output Table:** [Query5.md](csv_tables/Query5.md)


### Q06. Countries, cities, and monitoring locations

**Question:**

Which cities and monitoring locations belong to each country, including cities that do not yet have a monitoring location?

**SQL:**

```sql
SELECT
    co.country_name,
    co.country_code,
    c.city_name,
    ml.location_id,
    ml.location_name,
    ml.latitude,
    ml.longitude
FROM country AS co
JOIN city AS c
    ON c.country_id = co.country_id
LEFT JOIN monitoringlocation AS ml
    ON ml.city_id = c.city_id
ORDER BY co.country_name, c.city_name, ml.location_name;
```

**Result:**
![Query 6 Result](Query6.png)

**Full Output Table:** [Query6.md](csv_tables/Query6.md)


### Q07. Pollutant readings associated with generated alerts

**Question:**

For each generated alert, what pollutant concentrations were recorded in the AQI record that triggered the alert?

**SQL:**

```sql
SELECT
    pa.alert_id,
    u.full_name,
    c.city_name,
    aq.record_date,
    aq.aqi_value,
    p.pollutant_name,
    pr.concentration,
    p.measurement_unit
FROM pollutionalert AS pa
JOIN alertrule AS ar
    ON ar.rule_id = pa.rule_id
JOIN app_user AS u
    ON u.user_id = ar.user_id
JOIN city AS c
    ON c.city_id = ar.city_id
JOIN airqualityrecord AS aq
    ON aq.record_id = pa.record_id
JOIN pollutantreading AS pr
    ON pr.record_id = aq.record_id
JOIN pollutant AS p
    ON p.pollutant_id = pr.pollutant_id
ORDER BY pa.alert_id, p.pollutant_name;
```

**Result:**
![Query 7 Result](Query7.png)

**Full Output Table:** [Query7.md](csv_tables/Query7.md)


## GROUP BY and HAVING queries (Q08-Q11)

### Q08. Cities with average AQI above 100

**Question:**

Which cities have an average recorded AQI greater than 100?

**SQL:**

```sql
SELECT
    c.city_name,
    ROUND(AVG(aq.aqi_value), 2) AS average_aqi,
    COUNT(aq.record_id) AS total_records
FROM city AS c
JOIN monitoringlocation AS ml
    ON ml.city_id = c.city_id
JOIN airqualityrecord AS aq
    ON aq.location_id = ml.location_id
GROUP BY c.city_id, c.city_name
HAVING AVG(aq.aqi_value) > 100
ORDER BY average_aqi DESC;
```

**Result:**
![Query 8 Result](Query8.png)

**Full Output Table:** [Query8.md](csv_tables/Query8.md)


### Q09. Pollutants with at least 10 readings

**Question:**

What is the average concentration of each pollutant, considering only pollutants that have at least 10 recorded readings?

**SQL:**

```sql
SELECT
    p.pollutant_name,
    p.measurement_unit,
    ROUND(AVG(pr.concentration), 4) AS average_concentration,
    COUNT(*) AS reading_count
FROM pollutant AS p
JOIN pollutantreading AS pr
    ON pr.pollutant_id = p.pollutant_id
GROUP BY p.pollutant_id, p.pollutant_name, p.measurement_unit
HAVING COUNT(*) >= 10
ORDER BY p.pollutant_name;
```

**Result:**
![Query 9 Result](Query9.png)

**Full Output Table:** [Query9.md](csv_tables/Query9.md)


### Q10. Users who have received at least five alerts

**Question:**

Which users have received at least five pollution alerts in total?

**SQL:**

```sql
SELECT
    u.user_id,
    u.full_name,
    COUNT(pa.alert_id) AS total_alerts
FROM app_user AS u
JOIN alertrule AS ar
    ON ar.user_id = u.user_id
JOIN pollutionalert AS pa
    ON pa.rule_id = ar.rule_id
GROUP BY u.user_id, u.full_name
HAVING COUNT(pa.alert_id) >= 5
ORDER BY total_alerts DESC, u.full_name;
```

**Result:**
![Query 10 Result](Query10.png)

**Full Output Table:** [Query10.md](csv_tables/Query10.md)


### Q11. Cities monitored by at least two active alert rules

**Question:**

Which cities have at least two active user alert rules?

**SQL:**

```sql
SELECT
    c.city_name,
    COUNT(ar.rule_id) AS active_rule_count
FROM city AS c
JOIN alertrule AS ar
    ON ar.city_id = c.city_id
WHERE ar.is_active = TRUE
GROUP BY c.city_id, c.city_name
HAVING COUNT(ar.rule_id) >= 2
ORDER BY active_rule_count DESC, c.city_name;
```

**Result:**
![Query 11 Result](Query11.png)

**Full Output Table:** [Query11.md](csv_tables/Query11.md)


## Subquery queries (Q12-Q15)

### Q12. AQI records above the overall average (scalar subquery)

**Question:**

Which AQI records have a value greater than the average AQI across all monitoring locations and dates?

**SQL:**

```sql
SELECT
    record_id,
    record_date,
    aqi_value,
    aqi_category
FROM airqualityrecord
WHERE aqi_value > (
    SELECT AVG(aqi_value)
    FROM airqualityrecord
)
ORDER BY aqi_value DESC;
```

**Result:**
![Query 12 Result](Query12.png)

**Full Output Table:** [Query12.md](csv_tables/Query12.md)


### Q13. AQI records above their own city's average (correlated subquery)

**Question:**

Which AQI records have a value greater than the average AQI of the city where their monitoring location is situated?

**SQL:**

```sql
SELECT
    aq.record_id,
    c.city_name,
    aq.record_date,
    aq.aqi_value
FROM airqualityrecord AS aq
JOIN monitoringlocation AS ml
    ON ml.location_id = aq.location_id
JOIN city AS c
    ON c.city_id = ml.city_id
WHERE aq.aqi_value > (
    SELECT AVG(aq2.aqi_value)
    FROM airqualityrecord AS aq2
    JOIN monitoringlocation AS ml2
        ON ml2.location_id = aq2.location_id
    WHERE ml2.city_id = ml.city_id
)
ORDER BY c.city_name, aq.aqi_value DESC;
```

**Result:**
![Query 13 Result](Query13.png)

**Full Output Table:** [Query13.md](csv_tables/Query13.md)


### Q14. Users who have at least one unread alert (EXISTS subquery)

**Question:**

Which users currently have at least one unread pollution alert?

**SQL:**

```sql
SELECT
    u.user_id,
    u.full_name,
    u.email
FROM app_user AS u
WHERE EXISTS (
    SELECT 1
    FROM alertrule AS ar
    JOIN pollutionalert AS pa
        ON pa.rule_id = ar.rule_id
    WHERE ar.user_id = u.user_id
      AND pa.is_read = FALSE
)
ORDER BY u.full_name;
```

**Result:**
![Query 14 Result](Query14.png)

**Full Output Table:** [Query14.md](csv_tables/Query14.md)


### Q15. Forecasts above the historical average of their city (correlated subquery)

**Question:**

Which city forecasts predict an AQI greater than that city's average historical AQI?

**SQL:**

```sql
SELECT
    c.city_name,
    f.target_date,
    f.predicted_aqi
FROM aqiforecast AS f
JOIN city AS c
    ON c.city_id = f.city_id
WHERE f.predicted_aqi > (
    SELECT AVG(aq.aqi_value)
    FROM monitoringlocation AS ml
    JOIN airqualityrecord AS aq
        ON aq.location_id = ml.location_id
    WHERE ml.city_id = f.city_id
)
ORDER BY c.city_name, f.target_date;
```

**Result:**
![Query 15 Result](Query15.png)

**Full Output Table:** [Query15.md](csv_tables/Query15.md)


## Window function and CTE queries (Q16-Q18)

### Q16. Rank cities by average AQI (CTE and RANK window function)

**Question:**

How do the cities rank from highest to lowest average recorded AQI?

**SQL:**

```sql
WITH city_averages AS (
    SELECT
        c.city_id,
        c.city_name,
        AVG(aq.aqi_value) AS average_aqi
    FROM city AS c
    JOIN monitoringlocation AS ml
        ON ml.city_id = c.city_id
    JOIN airqualityrecord AS aq
        ON aq.location_id = ml.location_id
    GROUP BY c.city_id, c.city_name
)
SELECT
    city_name,
    ROUND(average_aqi, 2) AS average_aqi,
    RANK() OVER (ORDER BY average_aqi DESC) AS city_rank
FROM city_averages
ORDER BY city_rank, city_name;
```

**Result:**
![Query 16 Result](Query16.png)

**Full Output Table:** [Query16.md](csv_tables/Query16.md)


### Q17. Daily AQI changes by city (CTE and LAG window function)

**Question:**

For each city and date, what was the average AQI, the previous available date's average AQI, and the change between the two dates?

**SQL:**

```sql
WITH daily_city_aqi AS (
    SELECT
        c.city_id,
        c.city_name,
        aq.record_date,
        AVG(aq.aqi_value) AS average_aqi
    FROM city AS c
    JOIN monitoringlocation AS ml
        ON ml.city_id = c.city_id
    JOIN airqualityrecord AS aq
        ON aq.location_id = ml.location_id
    GROUP BY c.city_id, c.city_name, aq.record_date
),
with_previous_day AS (
    SELECT
        city_id,
        city_name,
        record_date,
        average_aqi,
        LAG(average_aqi) OVER (
            PARTITION BY city_id
            ORDER BY record_date
        ) AS previous_average_aqi
    FROM daily_city_aqi
)
SELECT
    city_name,
    record_date,
    ROUND(average_aqi, 2) AS average_aqi,
    ROUND(previous_average_aqi, 2) AS previous_average_aqi,
    ROUND(average_aqi - previous_average_aqi, 2) AS change_from_previous
FROM with_previous_day
ORDER BY city_name, record_date;
```

**Result:**
![Query 17 Result](Query17.png)

**Full Output Table:** [Query17.md](csv_tables/Query17.md)


### Q18. Latest AQI record for each monitoring location (ROW_NUMBER window function)

**Question:**

What is the latest available AQI record for each monitoring location?

**SQL:**

```sql
WITH ranked_records AS (
    SELECT
        c.city_name,
        ml.location_name,
        aq.record_id,
        aq.record_date,
        aq.aqi_value,
        aq.aqi_category,
        ROW_NUMBER() OVER (
            PARTITION BY ml.location_id
            ORDER BY aq.record_date DESC, aq.record_id DESC
        ) AS row_num
    FROM monitoringlocation AS ml
    JOIN city AS c
        ON c.city_id = ml.city_id
    JOIN airqualityrecord AS aq
        ON aq.location_id = ml.location_id
)
SELECT
    city_name,
    location_name,
    record_id,
    record_date,
    aqi_value,
    aqi_category
FROM ranked_records
WHERE row_num = 1
ORDER BY city_name, location_name;
```

**Result:**
![Query 18 Result](Query18.png)

**Full Output Table:** [Query18.md](csv_tables/Query18.md)


## Set operation queries (Q19-Q20)

### Q19. Cities with historical records or forecasts (UNION)

**Question:**

Which cities have either historical AQI records or at least one stored AQI forecast?

**SQL:**

```sql
SELECT c.city_id, c.city_name
FROM city AS c
WHERE EXISTS (
    SELECT 1
    FROM monitoringlocation AS ml
    JOIN airqualityrecord AS aq
        ON aq.location_id = ml.location_id
    WHERE ml.city_id = c.city_id
)
UNION
SELECT c.city_id, c.city_name
FROM city AS c
JOIN aqiforecast AS f
    ON f.city_id = c.city_id
ORDER BY city_name;
```

**Result:**
![Query 19 Result](Query19.png)

**Full Output Table:** [Query19.md](csv_tables/Query19.md)


### Q20. Cities with both historical records and forecasts (INTERSECT)

**Question:**

Which cities have both historical AQI records and at least one stored AQI forecast?

**SQL:**

```sql
SELECT c.city_id, c.city_name
FROM city AS c
WHERE EXISTS (
    SELECT 1
    FROM monitoringlocation AS ml
    JOIN airqualityrecord AS aq
        ON aq.location_id = ml.location_id
    WHERE ml.city_id = c.city_id
)
INTERSECT
SELECT c.city_id, c.city_name
FROM city AS c
JOIN aqiforecast AS f
    ON f.city_id = c.city_id
ORDER BY city_name;

```

**Result:**
![Query 20 Result](Query20.png)

**Full Output Table:** [Query20.md](csv_tables/Query20.md)

