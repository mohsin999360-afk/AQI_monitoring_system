# AirWatch: Entities and Relationships

This document presents the proposed data model for AirWatch. It describes how the information the system needs to store is organized into entities, attributes and relationships. The model is based on the 10 entities selected for the project and on the project's current requirements, and it may be refined as those requirements develop.

**Modeling note:** `PollutantReading` is modeled as a many-to-many (M:N) relationship between `AirQualityRecord` and `Pollutant`. One air quality record can include readings for many pollutants, and one pollutant can appear in the readings of many air quality records. The value that connects the two, `concentration`, is an attribute of the relationship itself and does not belong to either side alone.

For this reason, `PollutantReading` is not an additional conceptual entity. The conceptual model keeps the same 10 entities, and the pollutant readings are represented only as a relationship between two of them.

When the ER model is converted into PostgreSQL tables, this relationship will be implemented as an associative table. That table will link the two entities and store the `concentration` value for each combination of air quality record and pollutant.
# 1. Entity List and Attributes

## 1.1 Country

**Description:** Represents a country in which AirWatch monitors air quality. A country can contain multiple cities.

| Attribute | Data Type | Key | Nullable? | Unique? |
|---|---|---|---|---|
| `country_id` | INT | PK | No | Yes |
| `country_name` | VARCHAR(99) | — | No | Yes |
| `country_code` | CHAR(2) | — | No | Yes |

Example record:

| country_id | country_name | country_code |
|---:|---|---|
| 1 | Pakistan | PK |

## 1.2 City

**Description:** Represents a city within a country for which air quality information and forecasts are maintained.

| Attribute | Data Type | Key | Nullable? | Unique? |
|---|---|---|---|---|
| `city_id` | INT | PK | No | Yes |
| `country_id` | INT | FK | No | No |
| `city_name` | VARCHAR(101) | — | No | No |
| `latitude` | DECIMAL(9,6) | — | Yes | No |
| `longitude` | DECIMAL(9,6) | — | Yes | No |

**Additional constraint:** The combination of `country_id` and `city_name` must be unique.

Example record:

| city_id | country_id | city_name | latitude | longitude |
|---:|---:|---|---:|---:|
| 1 | 1 | Lahore | 31.520400 | 74.358700 |

## 1.3 MonitoringLocation

**Description:** Represents a particular air quality monitoring station or location within a city. Multiple monitoring locations may exist in one city.

| Attribute | Data Type | Key | Nullable? | Unique? |
|---|---|---|---|---|
| `location_id` | INT | PK | No | Yes |
| `city_id` | INT | FK | No | No |
| `location_name` | VARCHAR(150) | — | No | No |
| `latitude` | DECIMAL(9,6) | — | No | No |
| `longitude` | DECIMAL(9,6) | — | No | No |

Example records:

| location_id | city_id | location_name | latitude | longitude |
|---:|---:|---|---:|---:|
| 1 | 1 | Gulberg Monitoring Station | 31.510000 | 74.350000 |
| 2 | 1 | Model Town Monitoring Station | 31.480000 | 74.320000 |

## 1.4 AirQualityRecord

**Description:** Represents the daily air quality measurement recorded at a particular monitoring location. AirWatch stores one daily AQI record per monitoring location rather than multiple observations at different times during the day.

| Attribute | Data Type | Key | Nullable? | Unique? |
|---|---|---|---|---|
| `record_id` | INT | PK | No | Yes |
| `location_id` | INT | FK | No | No |
| `source_id` | INT | FK | No | No |
| `record_date` | DATE | — | No | No |
| `aqi_value` | DECIMAL(6,2) | — | No | No |
| `aqi_category` | VARCHAR(50) | — | No | No |

**Additional constraint:** The combination of `location_id` and `record_date` must be unique.

Example records:

| record_id | location_id | source_id | record_date | aqi_value | aqi_category |
|---:|---:|---:|---|---:|---|
| 101 | 1 | 1 | 2026-11-09 | 170 | Unhealthy |
| 102 | 2 | 1 | 2026-11-09 | 180 | Unhealthy |
| 103 | 1 | 1 | 2026-11-10 | 145 | Unhealthy for Sensitive Groups |

Records 101 and 102 belong to different monitoring locations in the same city on the same date.

## 1.5 Pollutant

**Description:** Represents a pollutant monitored by AirWatch. Examples include PM2.5, PM10, CO, NO2, SO2 and O3.

| Attribute | Data Type | Key | Nullable? | Unique? |
|---|---|---|---|---|
| `pollutant_id` | INT | PK | No | Yes |
| `pollutant_name` | VARCHAR(50) | — | No | Yes |
| `measurement_unit` | VARCHAR(30) | — | No | No |

Example records:

| pollutant_id | pollutant_name | measurement_unit |
|---:|---|---|
| 1 | PM2.5 | µg/m³ |
| 2 | PM10 | µg/m³ |
| 3 | CO | mg/m³ |
| 4 | NO2 | µg/m³ |
| 5 | SO2 | µg/m³ |
| 6 | O3 | µg/m³ |

## 1.6 AQIForecast

**Description:** Represents an AQI forecast retrieved for a particular city and future target date.

The agreed forecasting policy is:

- A forecast is retrieved three calendar days before its target date.
- Only one forecast is maintained for each city and target date.
- A subsequently retrieved forecast for the same city and target date must not replace the original.

| Attribute | Data Type | Key | Nullable? | Unique? |
|---|---|---|---|---|
| `forecast_id` | INT | PK | No | Yes |
| `city_id` | INT | FK | No | No |
| `source_id` | INT | FK | No | No |
| `target_date` | DATE | — | No | No |
| `retrieved_at` | DATETIME | — | No | No |
| `predicted_aqi` | DECIMAL(6,2) | — | No | No |
| `predicted_category` | VARCHAR(50) | — | No | No |

**Additional constraint:** The combination of `city_id` and `target_date` must be unique.

Example records:

| forecast_id | city_id | source_id | target_date | retrieved_at | predicted_aqi | predicted_category |
|---:|---:|---:|---|---|---:|---|
| 1 | 1 | 1 | 2026-11-09 | 2026-11-06 08:00 | 160 | Unhealthy |
| 2 | 1 | 1 | 2026-11-10 | 2026-11-07 08:00 | 175 | Unhealthy |

## 1.7 Source

**Description:** Represents an external data provider from which AirWatch obtains air quality measurements and AQI forecasts.

| Attribute | Data Type | Key | Nullable? | Unique? |
|---|---|---|---|---|
| `source_id` | INT | PK | No | Yes |
| `source_name` | VARCHAR(100) | — | No | Yes |
| `source_type` | VARCHAR(30) | — | No | No |
| `source_url` | VARCHAR(255) | — | Yes | No |

Example record:

| source_id | source_name | source_type | source_url |
|---:|---|---|---|
| 1 | Open-Meteo | API | https://open-meteo.com/ |

The actual provider will be finalized after testing API coverage and availability.

## 1.8 User

**Description:** Represents a registered user of AirWatch. Users can configure pollution thresholds for selected cities and view their generated pollution alerts.

| Attribute | Data Type | Key | Nullable? | Unique? |
|---|---|---|---|---|
| `user_id` | INT | PK | No | Yes |
| `full_name` | VARCHAR(100) | — | No | No |
| `email` | VARCHAR(255) | — | No | Yes |
| `password_hash` | VARCHAR(255) | — | No | No |
| `created_at` | DATETIME | — | No | No |

Example record:

| user_id | full_name | email | password_hash |
|---:|---|---|---|
| 1 | Ali Ahmed | ali@example.com | [Stored password hash] |

Passwords must be stored as hashes, not plain text.

## 1.9 AlertRule

**Description:** Represents a pollution threshold configured by a registered user for a particular city. For example, a user may configure a rule stating that they want an alert whenever Lahore's AQI exceeds 150.

| Attribute | Data Type | Key | Nullable? | Unique? |
|---|---|---|---|---|
| `rule_id` | INT | PK | No | Yes |
| `user_id` | INT | FK | No | No |
| `city_id` | INT | FK | No | No |
| `threshold_aqi` | DECIMAL(6,2) | — | No | No |
| `is_active` | BOOLEAN | — | No | No |
| `created_at` | DATETIME | — | No | No |

**Additional constraint:** The combination of `user_id` and `city_id` must be unique in this proposed design. A user can modify or deactivate their existing rule rather than creating another rule for the same city.

Example records:

| rule_id | user_id | city_id | threshold_aqi | is_active |
|---:|---:|---:|---:|---|
| 1 | 1 | 1 | 150 | TRUE |
| 2 | 2 | 1 | 100 | TRUE |

## 1.10 PollutionAlert

**Description:** Represents an alert generated when an AQI measurement exceeds the threshold specified in a user's active alert rule. An alert is associated with the particular air quality record that triggered it.

| Attribute | Data Type | Key | Nullable? | Unique? |
|---|---|---|---|---|
| `alert_id` | INT | PK | No | Yes |
| `rule_id` | INT | FK | No | No |
| `record_id` | INT | FK | No | No |
| `generated_at` | DATETIME | — | No | No |
| `is_read` | BOOLEAN | — | No | No |

**Additional constraint:** The combination of `rule_id` and `record_id` must be unique to prevent duplicate alerts for the same rule and measurement.

Example record:

| alert_id | rule_id | record_id | generated_at | is_read |
|---:|---:|---:|---|---|
| 1 | 1 | 101 | 2026-11-09 09:00 | FALSE |

---

# 2. Relationships and Cardinalities

The following relationships are expressed in plain English, with cardinality and participation.

| No. | Relationship | Cardinality | Participation |
|---|---|---|---|
| R1 | One Country contains many Cities. Each City belongs to exactly one Country. | 1:N | Country: Partial; City: Total |
| R2 | One City contains many MonitoringLocations. Each MonitoringLocation belongs to exactly one City. | 1:N | City: Partial; MonitoringLocation: Total |
| R3 | One MonitoringLocation has many AirQualityRecords. Each AirQualityRecord belongs to exactly one MonitoringLocation. | 1:N | MonitoringLocation: Partial; AirQualityRecord: Total |
| R4 | One AirQualityRecord can contain readings for many Pollutants. One Pollutant can appear in many AirQualityRecords. | M:N | AirQualityRecord: Partial; Pollutant: Partial |
| R5 | One City has many AQIForecasts. Each AQIForecast belongs to exactly one City. | 1:N | City: Partial; AQIForecast: Total |
| R6 | One Source provides many AirQualityRecords. Each AirQualityRecord comes from exactly one Source. | 1:N | Source: Partial; AirQualityRecord: Total |
| R7 | One Source provides many AQIForecasts. Each AQIForecast comes from exactly one Source. | 1:N | Source: Partial; AQIForecast: Total |
| R8 | One User can create many AlertRules. Each AlertRule belongs to exactly one User. | 1:N | User: Partial; AlertRule: Total |
| R9 | One City can have many AlertRules. Each AlertRule applies to exactly one City. | 1:N | City: Partial; AlertRule: Total |
| R10 | One AlertRule can generate many PollutionAlerts. Each PollutionAlert belongs to exactly one AlertRule. | 1:N | AlertRule: Partial; PollutionAlert: Total |
| R11 | One AirQualityRecord can trigger many PollutionAlerts. Each PollutionAlert is triggered by exactly one AirQualityRecord. | 1:N | AirQualityRecord: Partial; PollutionAlert: Total |

## 2.1 Understanding Participation

- **Total participation:** Every instance of the entity must participate in the relationship.
- **Partial participation:** An instance may exist without participating in the relationship.

For example, a city must belong to a country. Therefore, City has total participation in the Country-City relationship. A country may exist in the database before any of its cities are added, so Country has partial participation.

## 2.2 PollutantReading Relationship

The relationship between `AirQualityRecord` and `Pollutant` has an attribute called `concentration`.

For example, an air quality record may contain:

| record_id | pollutant_id | concentration |
|---:|---:|---:|
| 101 | 1 | 65.5 |
| 101 | 2 | 110.2 |
| 101 | 3 | 0.8 |

This means record 101 has readings for PM2.5, PM10 and CO.

In the ER diagram, draw an M:N relationship named `PollutantReading` and attach `concentration` to that relationship.

In MySQL, it will be implemented as an associative table:

| Attribute | Key |
|---|---|
| `record_id` | PK, FK |
| `pollutant_id` | PK, FK |
| `concentration` | — |

The combination of `record_id` and `pollutant_id` forms its composite primary key.

---

# 3. Weak Entities and Special Attributes

## 3.1 Weak Entities

**There are no weak entities in the current design.**

Each of the 10 entities has its own primary key:

- Country: `country_id`
- City: `city_id`
- MonitoringLocation: `location_id`
- AirQualityRecord: `record_id`
- Pollutant: `pollutant_id`
- AQIForecast: `forecast_id`
- Source: `source_id`
- User: `user_id`
- AlertRule: `rule_id`
- PollutionAlert: `alert_id`

A weak entity depends on an identifying owner entity for its identification and does not have an independent primary key in the usual ER model.

Although `PollutantReading` has a composite primary key made from two foreign keys, it is an associative relationship in this design. That does not automatically make it a weak entity.

## 3.2 Composite Attributes

A composite attribute can be divided into smaller meaningful attributes.

| Attribute | Possible Components |
|---|---|
| Full Name | First Name, Last Name |
| Coordinates | Latitude, Longitude |

For AirWatch, `full_name` could be represented as `first_name` and `last_name`. Geographical coordinates are already represented by separate `latitude` and `longitude` attributes in City and MonitoringLocation.

## 3.3 Multivalued Attributes

A multivalued attribute can have multiple values for a single entity instance.

Examples in AirWatch are represented through relationships rather than by storing multiple values in one attribute:

- A city may have multiple monitoring locations, represented by the 1:N relationship between City and MonitoringLocation.
- An air quality record may contain readings for multiple pollutants, represented through the M:N relationship with Pollutant.

Therefore, no multivalued attributes are required in the this entity design.

## 3.4 Derived Attributes

Derived attributes are calculated from other stored information rather than necessarily being stored themselves.

| Derived Attribute | Derived From | Explanation |
|---|---|---|
| Latest AQI of a City | AirQualityRecord | Retrieve the latest available daily records from its monitoring locations. |
| Average AQI of a City | AirQualityRecord | Calculate the average of available monitoring-location AQI values for a particular date. |
| Absolute Forecast Error | AQIForecast and AirQualityRecord | Calculate the absolute difference between predicted AQI and derived actual city-level AQI. |
| Number of Pollution Alerts | PollutionAlert | Count the alerts associated with a particular user. |
| AQI Status | AQI Value | Determine the category using the selected AQI standard's category ranges. |

These values can be calculated through SQL queries. Separate entities are not required for them.

---

# 4. Business Rules and Database Enforcement

The following business rules exceed the minimum requirement of eight.

| ID | Business Rule | Database Enforcement |
|---|---|---|
| BR-01 | Each City must belong to exactly one Country. | NOT NULL foreign key `country_id` in City. |
| BR-02 | Each MonitoringLocation must belong to exactly one City. | NOT NULL foreign key `city_id` in MonitoringLocation. |
| BR-03 | A MonitoringLocation can have only one daily AirQualityRecord for a particular date. | UNIQUE constraint on (`location_id`, `record_date`). |
| BR-04 | Each Pollutant can appear at most once in a particular AirQualityRecord. | Composite primary key on (`record_id`, `pollutant_id`) in PollutantReading. |
| BR-05 | Only one AQIForecast can exist for a particular City and target date. | UNIQUE constraint on (`city_id`, `target_date`). |
| BR-06 | A forecast must be retrieved three calendar days before its target date. | Python scheduling and validation logic. |
| BR-07 | A subsequently retrieved forecast must not replace an existing forecast for the same City and target date. | Unique constraint and application logic that skips existing forecasts. |
| BR-08 | Every AirQualityRecord and AQIForecast must be associated with exactly one Source. | NOT NULL foreign keys `source_id` in both tables. |
| BR-09 | Each AlertRule must belong to exactly one User and apply to exactly one City. | NOT NULL foreign keys `user_id` and `city_id` in AlertRule. |
| BR-10 | A user can have at most one AlertRule for a particular City in the proposed design. | UNIQUE constraint on (`user_id`, `city_id`). |
| BR-11 | A PollutionAlert is generated when a daily AQI measurement exceeds the threshold of an active AlertRule for that City. | Python application logic or a database trigger. |
| BR-12 | The same AlertRule and AirQualityRecord combination cannot generate duplicate PollutionAlerts. | UNIQUE constraint on (`rule_id`, `record_id`). |

### Additional Integrity Rules

- AQI values must not be negative: `CHECK (aqi_value >= 0)`.
- Pollutant concentrations must not be negative: `CHECK (concentration >= 0)`.
- Alert thresholds must be positive: `CHECK (threshold_aqi > 0)`.
- Email addresses must be unique: `UNIQUE (email)`.
- Required attributes must be `NOT NULL`.
- Foreign keys must reference existing records.

Rules involving multiple tables, such as checking whether a monitoring location belongs to the city associated with an alert rule, should be enforced using application logic or an appropriate database trigger. A simple CHECK constraint cannot enforce that cross-table condition.

---

# 5. Summary of the Data Model

**Conceptual entities:** 10  
**Relationships:** 11  
**M:N relationships:** 1 (`AirQualityRecord` — `Pollutant`)  
**Weak entities:** None identified  
**Associative table during relational mapping:** `PollutantReading`

| Entity | Primary Key | Important Foreign Keys |
|---|---|---|
| Country | `country_id` | — |
| City | `city_id` | `country_id` |
| MonitoringLocation | `location_id` | `city_id` |
| AirQualityRecord | `record_id` | `location_id`, `source_id` |
| Pollutant | `pollutant_id` | — |
| AQIForecast | `forecast_id` | `city_id`, `source_id` |
| Source | `source_id` | — |
| User | `user_id` | — |
| AlertRule | `rule_id` | `user_id`, `city_id` |
| PollutionAlert | `alert_id` | `rule_id`, `record_id` |

## 5.1 Important Design Decisions

1. `PollutantReading` is an M:N relationship with `concentration` as its relationship attribute.
2. `AirQualityRecord` is associated with `MonitoringLocation`, not directly with City. The city can be obtained through the monitoring location.
3. `AQIForecast` is associated directly with City because forecasts are city-level.
4. `PollutionAlert` is associated with both `AlertRule` and `AirQualityRecord`. This identifies the rule that generated the alert and the measurement that triggered it.
5. Forecast accuracy does not require a separate entity because the comparison can be performed using SQL queries.

This is a proposed logical design. In the ER diagram, represent the 10 entities and their relationships, and show `concentration` on the M:N `PollutantReading` relationship. The associative table will be created when converting the ER diagram into relational tables.
