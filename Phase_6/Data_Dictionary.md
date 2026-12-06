# AirWatch Database – Data Dictionary

## 1. Database overview

**Database:** AirWatch – AQI Monitoring, Forecasting and Analysis System  
**DBMS:** PostgreSQL  
**SQL client:** pgAdmin 4  
**Schema basis:** `AirWatch_PostgreSQL_DDL.sql`

The database contains **11 tables**: 10 tables corresponding to the conceptual entities and one associative table used to implement the many-to-many relationship between `AirQualityRecord` and `Pollutant`.

| No. | Table name in PostgreSQL | Purpose |
|---:|---|---|
| 1 | `country` | Stores the countries in which AirWatch tracks cities. |
| 2 | `city` | Stores cities and their country association and approximate coordinates. |
| 3 | `monitoringlocation` | Stores monitoring stations or locations within each city. |
| 4 | `source` | Stores information about external data providers. |
| 5 | `airqualityrecord` | Stores daily AQI values for monitoring locations. |
| 6 | `pollutant` | Stores the pollutants measured by the system and their units. |
| 7 | `pollutantreading` | Stores each pollutant concentration associated with an AQI record. |
| 8 | `aqiforecast` | Stores city-level AQI forecasts. |
| 9 | `app_user` | Stores registered user account information. |
| 10 | `alertrule` | Stores the AQI threshold configured by a user for a city. |
| 11 | `pollutionalert` | Stores alerts generated from alert rules and AQI records. |

### Naming note for PostgreSQL

The DDL creates table names without double quotes. PostgreSQL therefore stores and displays those identifiers in lowercase (for example, `Country` becomes `country` and `AirQualityRecord` becomes `airqualityrecord`). SQL statements can continue to use the names without quotes. The conceptual names are retained in the descriptions below for readability.

### Key and constraint notation

- **PK:** Primary key. Values are unique and cannot be NULL.
- **FK:** Foreign key. The column references a key in another table.
- **UQ:** Unique constraint. Duplicate values, or duplicate combinations, are rejected.
- **NN:** `NOT NULL`. A value must be supplied.
- **NULL allowed:** The column may be left without a value.
- **Identity:** PostgreSQL automatically generates a value when one is not explicitly supplied.
- **Default:** PostgreSQL supplies the stated value when an insert omits the column.

Unless otherwise stated, columns have no default value.

---

## 2. Detailed table dictionaries

## 2.1 Country

**PostgreSQL table:** `country`  
**Purpose:** Stores the countries in which the system monitors air quality. Each city is associated with one country.

| Column | Data type | Key | Nullable? | Unique? | Default | Description |
|---|---|---|---|---|---|---|
| `country_id` | INTEGER | PK | No | Yes | Generated identity | Unique identifier for each country. |
| `country_name` | VARCHAR(100) | — | No | Yes | None | Full name of the country, such as Pakistan or India. |
| `country_code` | CHAR(2) | — | No | Yes | None | Two-character country code, such as PK or IN. |

**Table constraints**

| Constraint | Type | Definition |
|---|---|---|
| `pk_country` | Primary key | `country_id` |
| `uq_country_name` | Unique | `country_name` |
| `uq_country_code` | Unique | `country_code` |

**Relationships:** One country can contain many cities. Each city must reference exactly one country through `city.country_id`.

---

## 2.2 City

**PostgreSQL table:** `city`  
**Purpose:** Stores cities covered by AirWatch. Each city belongs to one country and may have multiple monitoring locations, forecasts, and alert rules.

| Column | Data type | Key | Nullable? | Unique? | Default | Description |
|---|---|---|---|---|---|---|
| `city_id` | INTEGER | PK | No | Yes | Generated identity | Unique identifier for each city. |
| `country_id` | INTEGER | FK | No | No individually | None | References `country.country_id`; identifies the country containing the city. |
| `city_name` | VARCHAR(100) | — | No | No individually | None | Name of the city. |
| `latitude` | NUMERIC(9,6) | — | Yes | No | None | Approximate latitude of the city. |
| `longitude` | NUMERIC(9,6) | — | Yes | No | None | Approximate longitude of the city. |

**Table constraints**

| Constraint | Type | Definition |
|---|---|---|
| `pk_city` | Primary key | `city_id` |
| `uq_city_country_name` | Composite unique | `(country_id, city_name)` |
| `fk_city_country` | Foreign key | `country_id` references `country(country_id)` |
| `fk_city_country` referential actions | Referential action | `ON DELETE RESTRICT`, `ON UPDATE CASCADE` |

The composite unique constraint allows cities with the same name in different countries but prevents duplicate city names within one country.

**Relationships:** One country can contain many cities. One city can have many monitoring locations, AQI forecasts, and alert rules.

---

## 2.3 MonitoringLocation

**PostgreSQL table:** `monitoringlocation`  
**Purpose:** Stores air-quality monitoring stations or locations within a city. Daily AQI records are associated with these locations.

| Column | Data type | Key | Nullable? | Unique? | Default | Description |
|---|---|---|---|---|---|---|
| `location_id` | INTEGER | PK | No | Yes | Generated identity | Unique identifier for each monitoring location. |
| `city_id` | INTEGER | FK | No | No individually | None | References `city.city_id`; identifies the city where the location is situated. |
| `location_name` | VARCHAR(150) | — | No | No individually | None | Name or description of the monitoring location. |
| `latitude` | NUMERIC(9,6) | — | No | No | None | Latitude of the monitoring location. |
| `longitude` | NUMERIC(9,6) | — | No | No | None | Longitude of the monitoring location. |

**Table constraints**

| Constraint | Type | Definition |
|---|---|---|
| `pk_monitoring_location` | Primary key | `location_id` |
| `uq_location_city_name` | Composite unique | `(city_id, location_name)` |
| `fk_location_city` | Foreign key | `city_id` references `city(city_id)` |
| `fk_location_city` referential actions | Referential action | `ON DELETE RESTRICT`, `ON UPDATE CASCADE` |

**Relationships:** Each monitoring location belongs to exactly one city. One monitoring location can have many daily AQI records.

---

## 2.4 Source

**PostgreSQL table:** `source`  
**Purpose:** Stores the external services or providers from which AQI records and forecasts are obtained.

| Column | Data type | Key | Nullable? | Unique? | Default | Description |
|---|---|---|---|---|---|---|
| `source_id` | INTEGER | PK | No | Yes | Generated identity | Unique identifier for each data source. |
| `source_name` | VARCHAR(100) | — | No | Yes | None | Name of the data provider. |
| `source_type` | VARCHAR(30) | — | No | No | None | Type of provider, such as API. |
| `source_url` | VARCHAR(255) | — | Yes | No | None | Website or API documentation URL for the provider. |

**Table constraints**

| Constraint | Type | Definition |
|---|---|---|
| `pk_source` | Primary key | `source_id` |
| `uq_source_name` | Unique | `source_name` |

**Relationships:** One source can provide many AQI records and many AQI forecasts. Every AQI record and forecast must reference one source.

---

## 2.5 AirQualityRecord

**PostgreSQL table:** `airqualityrecord`  
**Purpose:** Stores the daily AQI value for a particular monitoring location, together with its date, category, and data source.

| Column | Data type | Key | Nullable? | Unique? | Default | Description |
|---|---|---|---|---|---|---|
| `record_id` | INTEGER | PK | No | Yes | Generated identity | Unique identifier for each daily AQI record. |
| `location_id` | INTEGER | FK | No | No individually | None | References `monitoringlocation.location_id`; identifies where the AQI was recorded. |
| `source_id` | INTEGER | FK | No | No individually | None | References `source.source_id`; identifies the provider of the record. |
| `record_date` | DATE | — | No | No individually | None | Calendar date represented by the AQI record. |
| `aqi_value` | NUMERIC(6,2) | — | No | No | None | Daily Air Quality Index value for the monitoring location. |
| `aqi_category` | VARCHAR(50) | — | No | No | None | Descriptive AQI category associated with the value, such as Good, Moderate, or Unhealthy. |

**Table constraints**

| Constraint | Type | Definition |
|---|---|---|
| `pk_air_quality_record` | Primary key | `record_id` |
| `uq_location_record_date` | Composite unique | `(location_id, record_date)` |
| `fk_record_location` | Foreign key | `location_id` references `monitoringlocation(location_id)` |
| `fk_record_location` referential actions | Referential action | `ON DELETE RESTRICT`, `ON UPDATE CASCADE` |
| `fk_record_source` | Foreign key | `source_id` references `source(source_id)` |
| `fk_record_source` referential actions | Referential action | `ON DELETE RESTRICT`, `ON UPDATE CASCADE` |
| `chk_record_aqi` | Check | `aqi_value >= 0` |

The composite unique constraint ensures that a monitoring location has at most one AQI record for a particular date. Different monitoring locations in the same city can have separate records for the same date.

**Relationships:** Each record belongs to exactly one monitoring location and one source. A record can have multiple pollutant readings and can trigger multiple pollution alerts.

---

## 2.6 Pollutant

**PostgreSQL table:** `pollutant`  
**Purpose:** Stores the pollutants tracked by AirWatch and the unit used to express each pollutant's concentration.

| Column | Data type | Key | Nullable? | Unique? | Default | Description |
|---|---|---|---|---|---|---|
| `pollutant_id` | INTEGER | PK | No | Yes | Generated identity | Unique identifier for each pollutant. |
| `pollutant_name` | VARCHAR(50) | — | No | Yes | None | Name or abbreviation of the pollutant, such as PM2.5, PM10, CO, NO2, SO2, or O3. |
| `measurement_unit` | VARCHAR(30) | — | No | No | None | Unit used to store the pollutant concentration, such as µg/m³ or mg/m³. |

**Table constraints**

| Constraint | Type | Definition |
|---|---|---|
| `pk_pollutant` | Primary key | `pollutant_id` |
| `uq_pollutant_name` | Unique | `pollutant_name` |

**Relationships:** A pollutant can have readings in many AQI records. The relationship is implemented through `pollutantreading`.

---

## 2.7 PollutantReading

**PostgreSQL table:** `pollutantreading`  
**Purpose:** Implements the many-to-many relationship between `AirQualityRecord` and `Pollutant`. It stores the concentration of a particular pollutant in a particular AQI record.

This is an **associative table**, not one of the 10 original conceptual entities.

| Column | Data type | Key | Nullable? | Unique? | Default | Description |
|---|---|---|---|---|---|---|
| `record_id` | INTEGER | Composite PK, FK | No | Unique as part of the composite key | None | References `airqualityrecord.record_id`; identifies the AQI record to which the reading belongs. |
| `pollutant_id` | INTEGER | Composite PK, FK | No | Unique as part of the composite key | None | References `pollutant.pollutant_id`; identifies the pollutant being measured. |
| `concentration` | NUMERIC(10,4) | — | No | No | None | Measured concentration of the pollutant in the unit specified by the related pollutant row. |

**Table constraints**

| Constraint | Type | Definition |
|---|---|---|
| `pk_pollutant_reading` | Composite primary key | `(record_id, pollutant_id)` |
| `fk_reading_record` | Foreign key | `record_id` references `airqualityrecord(record_id)` |
| `fk_reading_record` referential actions | Referential action | `ON DELETE CASCADE`, `ON UPDATE CASCADE` |
| `fk_reading_pollutant` | Foreign key | `pollutant_id` references `pollutant(pollutant_id)` |
| `fk_reading_pollutant` referential actions | Referential action | `ON DELETE RESTRICT`, `ON UPDATE CASCADE` |
| `chk_concentration` | Check | `concentration >= 0` |

The composite primary key prevents the same pollutant from being recorded more than once for a single AQI record.

**Relationships:** Each pollutant reading belongs to exactly one AQI record and exactly one pollutant. One AQI record can have many pollutant readings, and one pollutant can occur in many readings.

---

## 2.8 AQIForecast

**PostgreSQL table:** `aqiforecast`  
**Purpose:** Stores predicted AQI values for cities and target dates, including the time the forecast was retrieved and the provider that supplied it.

| Column | Data type | Key | Nullable? | Unique? | Default | Description |
|---|---|---|---|---|---|---|
| `forecast_id` | INTEGER | PK | No | Yes | Generated identity | Unique identifier for each forecast. |
| `city_id` | INTEGER | FK | No | No individually | None | References `city.city_id`; identifies the city for which the forecast is made. |
| `source_id` | INTEGER | FK | No | No individually | None | References `source.source_id`; identifies the forecast provider. |
| `target_date` | DATE | — | No | No individually | None | Date for which the AQI is predicted. |
| `retrieved_at` | TIMESTAMP WITH TIME ZONE | — | No | No | None | Date and time at which the forecast was retrieved from the provider. |
| `predicted_aqi` | NUMERIC(6,2) | — | No | No | None | Predicted AQI value for the target date. |
| `predicted_category` | VARCHAR(50) | — | No | No | None | Descriptive category associated with the predicted AQI. |

**Table constraints**

| Constraint | Type | Definition |
|---|---|---|
| `pk_aqi_forecast` | Primary key | `forecast_id` |
| `uq_city_target_date` | Composite unique | `(city_id, target_date)` |
| `fk_forecast_city` | Foreign key | `city_id` references `city(city_id)` |
| `fk_forecast_city` referential actions | Referential action | `ON DELETE RESTRICT`, `ON UPDATE CASCADE` |
| `fk_forecast_source` | Foreign key | `source_id` references `source(source_id)` |
| `fk_forecast_source` referential actions | Referential action | `ON DELETE RESTRICT`, `ON UPDATE CASCADE` |
| `chk_forecast_aqi` | Check | `predicted_aqi >= 0` |

The unique constraint permits only one stored forecast per city and target date. The project's rule to retrieve the forecast three calendar days before its target date, and not replace the original forecast with a later retrieval, must be handled by application or scheduling logic; the unique constraint alone does not enforce the retrieval date.

**Relationships:** Each forecast belongs to exactly one city and one source. A city and a source can each be associated with many forecasts.

---

## 2.9 User

**Conceptual entity:** User  
**PostgreSQL table:** `app_user`  
**Purpose:** Stores the account information of registered users who can configure alert rules and view pollution alerts.

| Column | Data type | Key | Nullable? | Unique? | Default | Description |
|---|---|---|---|---|---|---|
| `user_id` | INTEGER | PK | No | Yes | Generated identity | Unique identifier for each registered user. |
| `full_name` | VARCHAR(100) | — | No | No | None | User's display name. |
| `email` | VARCHAR(255) | — | No | Yes | None | User's email address; each account must have a distinct email. |
| `password_hash` | VARCHAR(255) | — | No | No | None | Hashed password value. Plaintext passwords must not be stored. |
| `created_at` | TIMESTAMP WITH TIME ZONE | — | No | No | `CURRENT_TIMESTAMP` | Date and time at which the user account was created. |

**Table constraints**

| Constraint | Type | Definition |
|---|---|---|
| `pk_app_user` | Primary key | `user_id` |
| `uq_app_user_email` | Unique | `email` |

**Relationships:** One user can create many alert rules. Each alert rule belongs to exactly one user.

---

## 2.10 AlertRule

**PostgreSQL table:** `alertrule`  
**Purpose:** Stores a user's AQI threshold for a selected city and whether that rule is currently active.

| Column | Data type | Key | Nullable? | Unique? | Default | Description |
|---|---|---|---|---|---|---|
| `rule_id` | INTEGER | PK | No | Yes | Generated identity | Unique identifier for each alert rule. |
| `user_id` | INTEGER | FK | No | No individually | None | References `app_user.user_id`; identifies the user who owns the rule. |
| `city_id` | INTEGER | FK | No | No individually | None | References `city.city_id`; identifies the city monitored by the rule. |
| `threshold_aqi` | NUMERIC(6,2) | — | No | No | None | AQI threshold configured by the user. An alert condition is evaluated when the relevant AQI exceeds this value. |
| `is_active` | BOOLEAN | — | No | No | `TRUE` | Indicates whether the alert rule is active. |
| `created_at` | TIMESTAMP WITH TIME ZONE | — | No | No | `CURRENT_TIMESTAMP` | Date and time at which the rule was created. |

**Table constraints**

| Constraint | Type | Definition |
|---|---|---|
| `pk_alert_rule` | Primary key | `rule_id` |
| `uq_rule_user_city` | Composite unique | `(user_id, city_id)` |
| `fk_rule_user` | Foreign key | `user_id` references `app_user(user_id)` |
| `fk_rule_user` referential actions | Referential action | `ON DELETE CASCADE`, `ON UPDATE CASCADE` |
| `fk_rule_city` | Foreign key | `city_id` references `city(city_id)` |
| `fk_rule_city` referential actions | Referential action | `ON DELETE RESTRICT`, `ON UPDATE CASCADE` |
| `chk_threshold` | Check | `threshold_aqi > 0` |

The composite unique constraint allows at most one rule per user per city. The user can change the threshold or deactivate the existing rule.

**Relationships:** Each alert rule belongs to exactly one user and one city. One alert rule can generate many pollution alerts.

---

## 2.11 PollutionAlert

**PostgreSQL table:** `pollutionalert`  
**Purpose:** Stores an alert generated when an AQI record satisfies an applicable user's alert rule. It records when the alert was generated and whether the user has read it.

| Column | Data type | Key | Nullable? | Unique? | Default | Description |
|---|---|---|---|---|---|---|
| `alert_id` | INTEGER | PK | No | Yes | Generated identity | Unique identifier for each pollution alert. |
| `rule_id` | INTEGER | FK | No | No individually | None | References `alertrule.rule_id`; identifies the rule that generated the alert. |
| `record_id` | INTEGER | FK | No | No individually | None | References `airqualityrecord.record_id`; identifies the AQI record that triggered the alert. |
| `generated_at` | TIMESTAMP WITH TIME ZONE | — | No | No | `CURRENT_TIMESTAMP` | Date and time at which the alert was generated. |
| `is_read` | BOOLEAN | — | No | No | `FALSE` | Indicates whether the user has read the alert. |

**Table constraints**

| Constraint | Type | Definition |
|---|---|---|
| `pk_pollution_alert` | Primary key | `alert_id` |
| `uq_alert_rule_record` | Composite unique | `(rule_id, record_id)` |
| `fk_alert_rule` | Foreign key | `rule_id` references `alertrule(rule_id)` |
| `fk_alert_rule` referential actions | Referential action | `ON DELETE CASCADE`, `ON UPDATE CASCADE` |
| `fk_alert_record` | Foreign key | `record_id` references `airqualityrecord(record_id)` |
| `fk_alert_record` referential actions | Referential action | `ON DELETE RESTRICT`, `ON UPDATE CASCADE` |

The composite unique constraint prevents the same alert rule from generating duplicate alerts for the same AQI record.

**Relationships:** Each pollution alert belongs to exactly one alert rule and references exactly one AQI record. One alert rule and one AQI record can each be associated with many pollution alerts.

---

## 3. Foreign-key reference summary

| Child table and column | Parent table and column | Nullable? | ON DELETE | ON UPDATE |
|---|---|---|---|---|
| `city.country_id` | `country.country_id` | No | RESTRICT | CASCADE |
| `monitoringlocation.city_id` | `city.city_id` | No | RESTRICT | CASCADE |
| `airqualityrecord.location_id` | `monitoringlocation.location_id` | No | RESTRICT | CASCADE |
| `airqualityrecord.source_id` | `source.source_id` | No | RESTRICT | CASCADE |
| `pollutantreading.record_id` | `airqualityrecord.record_id` | No | CASCADE | CASCADE |
| `pollutantreading.pollutant_id` | `pollutant.pollutant_id` | No | RESTRICT | CASCADE |
| `aqiforecast.city_id` | `city.city_id` | No | RESTRICT | CASCADE |
| `aqiforecast.source_id` | `source.source_id` | No | RESTRICT | CASCADE |
| `alertrule.user_id` | `app_user.user_id` | No | CASCADE | CASCADE |
| `alertrule.city_id` | `city.city_id` | No | RESTRICT | CASCADE |
| `pollutionalert.rule_id` | `alertrule.rule_id` | No | CASCADE | CASCADE |
| `pollutionalert.record_id` | `airqualityrecord.record_id` | No | RESTRICT | CASCADE |

`SET NULL` is not used in this schema because all foreign-key columns represent mandatory relationships and are declared `NOT NULL`.

---

## 4. Check constraints and other important rules

| Constraint name | Table | Rule enforced |
|---|---|---|
| `chk_record_aqi` | `airqualityrecord` | AQI value must be zero or greater. |
| `chk_concentration` | `pollutantreading` | Pollutant concentration must be zero or greater. |
| `chk_forecast_aqi` | `aqiforecast` | Predicted AQI must be zero or greater. |
| `chk_threshold` | `alertrule` | Alert threshold must be greater than zero. |

Other rules are enforced by primary keys, foreign keys, unique constraints, or application logic:

- A monitoring location can have at most one daily AQI record for a given date: `UNIQUE(location_id, record_date)`.
- A pollutant can occur at most once in one AQI record: composite primary key `(record_id, pollutant_id)`.
- A city can have only one stored forecast per target date: `UNIQUE(city_id, target_date)`.
- A user can have at most one alert rule per city: `UNIQUE(user_id, city_id)`.
- One rule cannot create duplicate alerts for the same AQI record: `UNIQUE(rule_id, record_id)`.
- Forecast retrieval three days before the target date and retaining the first forecast are application/scheduling rules.
- Alert generation must check that the rule is active, the AQI exceeds its threshold, and the record's city matches the rule's city. These cross-table conditions are not enforced by the listed foreign keys and simple check constraints.

---

## 5. Important data-domain notes

1. **AQI values:** `aqi_value` and `predicted_aqi` are stored as `NUMERIC(6,2)` and are constrained to be non-negative. The DDL does not impose an upper AQI limit.
2. **AQI categories:** `aqi_category` and `predicted_category` are text columns. The DDL does not restrict them to a fixed list of category names.
3. **Coordinates:** City coordinates may be NULL. Monitoring-location coordinates are mandatory. The DDL does not add latitude/longitude range checks.
4. **Pollutant units:** The unit is recorded in `pollutant.measurement_unit`. A reading's `concentration` should use the unit defined for its pollutant.
5. **Timestamps:** `TIMESTAMP WITH TIME ZONE` stores timezone-aware timestamps. `CURRENT_TIMESTAMP` is used as the default for account creation, alert-rule creation, and alert generation.
6. **Password storage:** `password_hash` must contain a secure password hash, not the original password.
7. **Synthetic sample data:** Rows inserted by the sample-data script are demonstration data and should not be represented as verified official measurements.

---

## 6. Summary

The AirWatch PostgreSQL database consists of 11 tables. Each table has a defined purpose, attributes, data types, key structure, nullability rules, and constraints. The foreign-key relationships maintain referential integrity, while unique and check constraints enforce important data rules. Rules involving multiple related tables or scheduling behavior are handled by application logic or database triggers rather than by simple column constraints.
