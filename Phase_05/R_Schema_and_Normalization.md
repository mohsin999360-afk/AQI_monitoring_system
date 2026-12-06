# AirWatch – Relational Schema, ERD Mapping, Functional Dependencies and Normalization

## 1. Design assumptions

### Design decisions

- The conceptual model contains 10 entities: `Country`, `City`, `MonitoringLocation`, `AirQualityRecord`, `Pollutant`, `AQIForecast`, `Source`, `User`, `AlertRule`, and `PollutionAlert`.
- `PollutantReading` is the associative relation created from the many-to-many relationship between `AirQualityRecord` and `Pollutant`. It is not counted as an additional conceptual entity.
- AQI records are daily: a monitoring location can have at most one AQI record for a date.
- Forecasts are city-level: one forecast is stored per city and target date. The first forecast retrieved for that city/date is retained.
- An alert rule belongs to one user and one city. A user can have at most one rule for a given city.
- A pollution alert is associated with the rule that caused it and the AQI record that triggered it.
- Historical AQI and forecast data should not be casually deleted. The application should normally deactivate records or retain them for historical analysis.

---

## 2. ERD-to-relational mapping

The following mapping steps show how the conceptual ER model becomes relations.

### Step 1 – Map strong (regular) entities

Create one relation for each strong entity. Use its identifier as the primary key and include its simple attributes.

| ER entity | Relational table | Primary key |
|---|---|---|
| Country | `Country` | `country_id` |
| City | `City` | `city_id` |
| MonitoringLocation | `MonitoringLocation` | `location_id` |
| AirQualityRecord | `AirQualityRecord` | `record_id` |
| Pollutant | `Pollutant` | `pollutant_id` |
| AQIForecast | `AQIForecast` | `forecast_id` |
| Source | `Source` | `source_id` |
| User | `app_user` | `user_id` |
| AlertRule | `AlertRule` | `rule_id` |
| PollutionAlert | `PollutionAlert` | `alert_id` |

### Step 2 – Map one-to-many (1:N) relationships

For each 1:N relationship, place the primary key of the 1-side as a foreign key in the relation on the N-side.

| Relationship | Mapping performed |
|---|---|
| Country contains City | Add `country_id` to `City`. |
| City contains MonitoringLocation | Add `city_id` to `MonitoringLocation`. |
| MonitoringLocation has AirQualityRecord | Add `location_id` to `AirQualityRecord`. |
| City has AQIForecast | Add `city_id` to `AQIForecast`. |
| Source provides AirQualityRecord | Add `source_id` to `AirQualityRecord`. |
| Source provides AQIForecast | Add `source_id` to `AQIForecast`. |
| User creates AlertRule | Add `user_id` to `AlertRule`. |
| City has AlertRule | Add `city_id` to `AlertRule`. |
| AlertRule generates PollutionAlert | Add `rule_id` to `PollutionAlert`. |
| AirQualityRecord triggers PollutionAlert | Add `record_id` to `PollutionAlert`. |

All these foreign keys are `NOT NULL`, because every row on the N-side must be associated with exactly one row on the 1-side.

### Step 3 – Map the many-to-many (M:N) relationship

`AirQualityRecord` and `Pollutant` have an M:N relationship. Create a separate associative relation named `PollutantReading`.

- `record_id` is a foreign key referencing `AirQualityRecord`.
- `pollutant_id` is a foreign key referencing `Pollutant`.
- `concentration` is an attribute of the relationship.
- The combination `(record_id, pollutant_id)` is the composite primary key. It prevents the same pollutant from appearing more than once in one AQI record.

### Step 4 – Map composite attributes

Composite attributes are represented by their simple components.

- A location's coordinates are stored as `latitude` and `longitude`, not as one combined attribute.
- A person's name could be divided into first and last names. This design instead uses `full_name` because the project only needs to display the name and does not require separate name components.

### Step 5 – Map multivalued attributes

There are no multivalued attributes stored directly in the current entity tables.

For example, a record can have readings for several pollutants. These are represented by the `PollutantReading` associative relation rather than by storing a list of pollutant values in one column.

### Step 6 – Map derived attributes

Derived values are calculated when required instead of being stored as ordinary attributes.

Examples:
- City average AQI for a date: calculated from the daily AQI records of that city's monitoring locations.
- Forecast error: `ABS(predicted_aqi - actual_city_aqi)`.
- Number of alerts for a user: calculated by counting the user's alerts.
- Current/latest AQI: obtained from the most recent available daily record.

### Step 7 – Weak entities

There are no weak entities in the current ER model. Every conceptual entity has its own primary key. `PollutantReading` has a composite primary key because it represents an M:N relationship; this alone does not make it a weak entity.

---

## 3. Complete relational schema

Notation:
- **PK** = primary key
- **FK** = foreign key
- **NN** = NOT NULL
- **UQ** = UNIQUE
- `ON DELETE` and `ON UPDATE` actions are specified in the SQL definition in Section 4.

### 3.1 Country

```text
Country(
    country_id INTEGER PK,
    country_name VARCHAR(100) NN UQ,
    country_code CHAR(2) NN UQ
)
```

### 3.2 City

```text
City(
    city_id INTEGER PK,
    country_id INTEGER NN FK -> Country(country_id),
    city_name VARCHAR(100) NN,
    latitude NUMERIC(9,6) NULL,
    longitude NUMERIC(9,6) NULL,
    UQ(country_id, city_name)
)
```

The composite unique constraint allows two countries to have cities with the same name while preventing duplicate city names within the same country.

### 3.3 MonitoringLocation

```text
MonitoringLocation(
    location_id INTEGER PK,
    city_id INTEGER NN FK -> City(city_id),
    location_name VARCHAR(150) NN,
    latitude NUMERIC(9,6) NN,
    longitude NUMERIC(9,6) NN,
    UQ(city_id, location_name)
)
```

The unique constraint prevents duplicate monitoring-location names within one city. If the project later identifies locations using a provider-specific station code, that code can be added as another unique attribute.

### 3.4 Source

```text
Source(
    source_id INTEGER PK,
    source_name VARCHAR(100) NN UQ,
    source_type VARCHAR(30) NN,
    source_url VARCHAR(255) NULL
)
```

### 3.5 AirQualityRecord

```text
AirQualityRecord(
    record_id INTEGER PK,
    location_id INTEGER NN FK -> MonitoringLocation(location_id),
    source_id INTEGER NN FK -> Source(source_id),
    record_date DATE NN,
    aqi_value NUMERIC(6,2) NN,
    aqi_category VARCHAR(50) NN,
    UQ(location_id, record_date)
)
```

The unique constraint enforces at most one daily AQI record for each monitoring location and date.

### 3.6 Pollutant

```text
Pollutant(
    pollutant_id INTEGER PK,
    pollutant_name VARCHAR(50) NN UQ,
    measurement_unit VARCHAR(30) NN
)
```

### 3.7 PollutantReading

```text
PollutantReading(
    record_id INTEGER NN FK -> AirQualityRecord(record_id),
    pollutant_id INTEGER NN FK -> Pollutant(pollutant_id),
    concentration NUMERIC(10,4) NN,
    PK(record_id, pollutant_id)
)
```

This is the associative relation for the M:N relationship. The composite primary key also prevents duplicate readings for the same pollutant in one daily record.

### 3.8 AQIForecast

```text
AQIForecast(
    forecast_id INTEGER PK,
    city_id INTEGER NN FK -> City(city_id),
    source_id INTEGER NN FK -> Source(source_id),
    target_date DATE NN,
    retrieved_at TIMESTAMP WITH TIME ZONE NN,
    predicted_aqi NUMERIC(6,2) NN,
    predicted_category VARCHAR(50) NN,
    UQ(city_id, target_date)
)
```

The unique constraint ensures that only one forecast is retained for a city and target date. The rule that a forecast is retrieved three calendar days before its target date, and that a later forecast must not replace it, is enforced by application/scheduling logic rather than by this unique constraint alone.

### 3.9 User

```text
app_user(
    user_id INTEGER PK,
    full_name VARCHAR(100) NN,
    email VARCHAR(255) NN UQ,
    password_hash VARCHAR(255) NN,
    created_at TIMESTAMP WITH TIME ZONE NN
)
```

Only a password hash is stored; plaintext passwords must not be stored.

### 3.10 AlertRule

```text
AlertRule(
    rule_id INTEGER PK,
    user_id INTEGER NN FK -> app_user(user_id),
    city_id INTEGER NN FK -> City(city_id),
    threshold_aqi NUMERIC(6,2) NN,
    is_active BOOLEAN NN,
    created_at TIMESTAMP WITH TIME ZONE NN,
    UQ(user_id, city_id)
)
```

The unique constraint implements the selected rule of one alert rule per user per city. The user can modify the threshold or deactivate the existing rule.

### 3.11 PollutionAlert

```text
PollutionAlert(
    alert_id INTEGER PK,
    rule_id INTEGER NN FK -> AlertRule(rule_id),
    record_id INTEGER NN FK -> AirQualityRecord(record_id),
    generated_at TIMESTAMP WITH TIME ZONE NN,
    is_read BOOLEAN NN,
    UQ(rule_id, record_id)
)
```

The unique constraint prevents the same rule from generating duplicate alerts for the same AQI record.

---

## 4. PostgreSQL DDL with primary keys, foreign keys and referential actions

The following is PostgreSQL SQL, not MySQL SQL. It uses identity columns instead of `AUTO_INCREMENT`, `NUMERIC` instead of `DECIMAL` (both are supported by PostgreSQL, but `NUMERIC` is used consistently here), and `TIMESTAMP WITH TIME ZONE` instead of MySQL's `DATETIME`. It does not use the MySQL-only `ENGINE = InnoDB` clause.

Open pgAdmin 4, select the target PostgreSQL database, open **Query Tool**, paste this script, and execute it. Run it in a new/empty schema because the table names must not already exist.

The conceptual entity `User` is implemented as the physical table `app_user` to avoid any ambiguity with SQL's `USER` keyword.

```sql
CREATE TABLE Country (
    country_id INTEGER GENERATED BY DEFAULT AS IDENTITY,
    country_name VARCHAR(100) NOT NULL,
    country_code CHAR(2) NOT NULL,
    CONSTRAINT pk_country PRIMARY KEY (country_id),
    CONSTRAINT uq_country_name UNIQUE (country_name),
    CONSTRAINT uq_country_code UNIQUE (country_code)
);

CREATE TABLE City (
    city_id INTEGER GENERATED BY DEFAULT AS IDENTITY,
    country_id INTEGER NOT NULL,
    city_name VARCHAR(100) NOT NULL,
    latitude NUMERIC(9,6),
    longitude NUMERIC(9,6),
    CONSTRAINT pk_city PRIMARY KEY (city_id),
    CONSTRAINT uq_city_country_name UNIQUE (country_id, city_name),
    CONSTRAINT fk_city_country
        FOREIGN KEY (country_id)
        REFERENCES Country(country_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

CREATE TABLE MonitoringLocation (
    location_id INTEGER GENERATED BY DEFAULT AS IDENTITY,
    city_id INTEGER NOT NULL,
    location_name VARCHAR(150) NOT NULL,
    latitude NUMERIC(9,6) NOT NULL,
    longitude NUMERIC(9,6) NOT NULL,
    CONSTRAINT pk_monitoring_location PRIMARY KEY (location_id),
    CONSTRAINT uq_location_city_name UNIQUE (city_id, location_name),
    CONSTRAINT fk_location_city
        FOREIGN KEY (city_id)
        REFERENCES City(city_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

CREATE TABLE Source (
    source_id INTEGER GENERATED BY DEFAULT AS IDENTITY,
    source_name VARCHAR(100) NOT NULL,
    source_type VARCHAR(30) NOT NULL,
    source_url VARCHAR(255),
    CONSTRAINT pk_source PRIMARY KEY (source_id),
    CONSTRAINT uq_source_name UNIQUE (source_name)
);

CREATE TABLE AirQualityRecord (
    record_id INTEGER GENERATED BY DEFAULT AS IDENTITY,
    location_id INTEGER NOT NULL,
    source_id INTEGER NOT NULL,
    record_date DATE NOT NULL,
    aqi_value NUMERIC(6,2) NOT NULL,
    aqi_category VARCHAR(50) NOT NULL,
    CONSTRAINT pk_air_quality_record PRIMARY KEY (record_id),
    CONSTRAINT uq_location_record_date UNIQUE (location_id, record_date),
    CONSTRAINT fk_record_location
        FOREIGN KEY (location_id)
        REFERENCES MonitoringLocation(location_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_record_source
        FOREIGN KEY (source_id)
        REFERENCES Source(source_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT chk_record_aqi CHECK (aqi_value >= 0)
);

CREATE TABLE Pollutant (
    pollutant_id INTEGER GENERATED BY DEFAULT AS IDENTITY,
    pollutant_name VARCHAR(50) NOT NULL,
    measurement_unit VARCHAR(30) NOT NULL,
    CONSTRAINT pk_pollutant PRIMARY KEY (pollutant_id),
    CONSTRAINT uq_pollutant_name UNIQUE (pollutant_name)
);

CREATE TABLE PollutantReading (
    record_id INTEGER NOT NULL,
    pollutant_id INTEGER NOT NULL,
    concentration NUMERIC(10,4) NOT NULL,
    CONSTRAINT pk_pollutant_reading PRIMARY KEY (record_id, pollutant_id),
    CONSTRAINT fk_reading_record
        FOREIGN KEY (record_id)
        REFERENCES AirQualityRecord(record_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_reading_pollutant
        FOREIGN KEY (pollutant_id)
        REFERENCES Pollutant(pollutant_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT chk_concentration CHECK (concentration >= 0)
);

CREATE TABLE AQIForecast (
    forecast_id INTEGER GENERATED BY DEFAULT AS IDENTITY,
    city_id INTEGER NOT NULL,
    source_id INTEGER NOT NULL,
    target_date DATE NOT NULL,
    retrieved_at TIMESTAMP WITH TIME ZONE NOT NULL,
    predicted_aqi NUMERIC(6,2) NOT NULL,
    predicted_category VARCHAR(50) NOT NULL,
    CONSTRAINT pk_aqi_forecast PRIMARY KEY (forecast_id),
    CONSTRAINT uq_city_target_date UNIQUE (city_id, target_date),
    CONSTRAINT fk_forecast_city
        FOREIGN KEY (city_id)
        REFERENCES City(city_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_forecast_source
        FOREIGN KEY (source_id)
        REFERENCES Source(source_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT chk_forecast_aqi CHECK (predicted_aqi >= 0)
);

CREATE TABLE app_user (
    user_id INTEGER GENERATED BY DEFAULT AS IDENTITY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_app_user PRIMARY KEY (user_id),
    CONSTRAINT uq_app_user_email UNIQUE (email)
);

CREATE TABLE AlertRule (
    rule_id INTEGER GENERATED BY DEFAULT AS IDENTITY,
    user_id INTEGER NOT NULL,
    city_id INTEGER NOT NULL,
    threshold_aqi NUMERIC(6,2) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_alert_rule PRIMARY KEY (rule_id),
    CONSTRAINT uq_rule_user_city UNIQUE (user_id, city_id),
    CONSTRAINT fk_rule_user
        FOREIGN KEY (user_id)
        REFERENCES app_user(user_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_rule_city
        FOREIGN KEY (city_id)
        REFERENCES City(city_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT chk_threshold CHECK (threshold_aqi > 0)
);

CREATE TABLE PollutionAlert (
    alert_id INTEGER GENERATED BY DEFAULT AS IDENTITY,
    rule_id INTEGER NOT NULL,
    record_id INTEGER NOT NULL,
    generated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT pk_pollution_alert PRIMARY KEY (alert_id),
    CONSTRAINT uq_alert_rule_record UNIQUE (rule_id, record_id),
    CONSTRAINT fk_alert_rule
        FOREIGN KEY (rule_id)
        REFERENCES AlertRule(rule_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_alert_record
        FOREIGN KEY (record_id)
        REFERENCES AirQualityRecord(record_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);
```

### 4.1 Why each referential action was selected

| Foreign key relationship | ON DELETE | ON UPDATE | Reason |
|---|---|---|---|
| `City.country_id` → `Country.country_id` | RESTRICT | CASCADE | A country with cities should not be deleted accidentally. If its key is changed, propagate the change. |
| `MonitoringLocation.city_id` → `City.city_id` | RESTRICT | CASCADE | A city with monitoring locations should not be deleted while those locations exist. |
| `AirQualityRecord.location_id` → `MonitoringLocation.location_id` | RESTRICT | CASCADE | Preserve historical AQI records and prevent deletion of a location that has records. |
| `AirQualityRecord.source_id` → `Source.source_id` | RESTRICT | CASCADE | Do not delete a data provider while its records refer to it; source provenance is important. |
| `PollutantReading.record_id` → `AirQualityRecord.record_id` | CASCADE | CASCADE | A reading is dependent on its AQI record. If a record is deliberately deleted, its component readings have no independent meaning. |
| `PollutantReading.pollutant_id` → `Pollutant.pollutant_id` | RESTRICT | CASCADE | Do not delete a pollutant definition while readings use it. |
| `AQIForecast.city_id` → `City.city_id` | RESTRICT | CASCADE | Retain forecasts for historical analysis; do not delete a city that has forecasts. |
| `AQIForecast.source_id` → `Source.source_id` | RESTRICT | CASCADE | Preserve the source information associated with every forecast. |
| `AlertRule.user_id` → `app_user.user_id` | CASCADE | CASCADE | If a user account is deleted, that user's rules are deleted as dependent data. Their alerts are then removed through the rule-to-alert cascade. |
| `AlertRule.city_id` → `City.city_id` | RESTRICT | CASCADE | A city used by alert rules cannot be deleted until those rules are removed. |
| `PollutionAlert.rule_id` → `AlertRule.rule_id` | CASCADE | CASCADE | An alert is generated because of a rule; if the rule is deleted, its dependent alerts are deleted. |
| `PollutionAlert.record_id` → `AirQualityRecord.record_id` | RESTRICT | CASCADE | Keep the triggering AQI record while an alert refers to it, preserving the explanation for the alert. |

**Important distinction:** `ON DELETE CASCADE` is used only where child rows are dependent on the parent. `RESTRICT` protects reference/master data and historical records. `ON UPDATE CASCADE` is included consistently so that a changed referenced key propagates; in practice, surrogate IDs should be treated as stable and should rarely be updated.

`SET NULL` is not used in this design because every foreign key represents a required relationship and is therefore `NOT NULL`. Using `SET NULL` would contradict that requirement. If a relationship were optional, its foreign key would first need to allow `NULL`; only then would `ON DELETE SET NULL` be appropriate.

---

## 5. Functional dependencies

A functional dependency (FD) `X → Y` means that a value of attribute set X determines exactly one value of attribute set Y.

For each table below, the primary-key dependency is shown. Candidate alternate keys are also included where a UNIQUE constraint exists.

| Table | Functional dependencies |
|---|---|
| `Country` | `country_id → country_name, country_code`; `country_name → country_id, country_code`; `country_code → country_id, country_name` |
| `City` | `city_id → country_id, city_name, latitude, longitude`; `(country_id, city_name) → city_id, latitude, longitude` |
| `MonitoringLocation` | `location_id → city_id, location_name, latitude, longitude`; `(city_id, location_name) → location_id, latitude, longitude` |
| `Source` | `source_id → source_name, source_type, source_url`; `source_name → source_id, source_type, source_url` |
| `AirQualityRecord` | `record_id → location_id, source_id, record_date, aqi_value, aqi_category`; `(location_id, record_date) → record_id, source_id, aqi_value, aqi_category` |
| `Pollutant` | `pollutant_id → pollutant_name, measurement_unit`; `pollutant_name → pollutant_id, measurement_unit` |
| `PollutantReading` | `(record_id, pollutant_id) → concentration` |
| `AQIForecast` | `forecast_id → city_id, source_id, target_date, retrieved_at, predicted_aqi, predicted_category`; `(city_id, target_date) → forecast_id, source_id, retrieved_at, predicted_aqi, predicted_category` |
| `app_user` (conceptual entity: User) | `user_id → full_name, email, password_hash, created_at`; `email → user_id, full_name, password_hash, created_at` |
| `AlertRule` | `rule_id → user_id, city_id, threshold_aqi, is_active, created_at`; `(user_id, city_id) → rule_id, threshold_aqi, is_active, created_at` |
| `PollutionAlert` | `alert_id → rule_id, record_id, generated_at, is_read`; `(rule_id, record_id) → alert_id, generated_at, is_read` |

---

## 6. Normalization proof
The following two examples show how unnormalized data is separated into relations that satisfy 3NF and BCNF.

### Example A – Daily AQI data with repeating pollutant readings

#### A1. Unnormalized form (UNF)

Suppose a single imported row stores a location's daily AQI and a repeating list of pollutant readings:

```text
DailyAQI_UNF(
    record_id,
    location_id,
    location_name,
    city_id,
    city_name,
    country_id,
    country_name,
    source_id,
    source_name,
    record_date,
    aqi_value,
    aqi_category,
    {
        pollutant_id,
        pollutant_name,
        measurement_unit,
        concentration
    }
)
```

The braces represent a repeating group: one AQI record may contain multiple pollutant readings. This is not a proper 1NF relation because the pollutant group is multivalued within a row.

#### A2. Convert to First Normal Form (1NF)

Make every attribute atomic and create one row for each pollutant reading. The resulting flattened relation is:

```text
DailyAQI_1NF(
    record_id,
    location_id,
    location_name,
    city_id,
    city_name,
    country_id,
    country_name,
    source_id,
    source_name,
    record_date,
    aqi_value,
    aqi_category,
    pollutant_id,
    pollutant_name,
    measurement_unit,
    concentration
)
```

A candidate key for this flattened relation is `(record_id, pollutant_id)`, assuming one reading per pollutant per AQI record.

Relevant dependencies include:

```text
record_id -> location_id, source_id, record_date, aqi_value, aqi_category
location_id -> location_name, city_id
city_id -> city_name, country_id
country_id -> country_name
source_id -> source_name
pollutant_id -> pollutant_name, measurement_unit
(record_id, pollutant_id) -> concentration
```

The flattened table has partial dependencies because many non-key attributes depend on only part of the composite key. It also has transitive dependencies, such as `record_id -> location_id -> city_id -> country_id -> country_name`.

#### A3. Convert to Second Normal Form (2NF)

Remove partial dependencies by separating attributes that depend only on `record_id` or only on `pollutant_id`.

Create:

```text
AirQualityRecord(
    record_id,
    location_id,
    source_id,
    record_date,
    aqi_value,
    aqi_category
)

Pollutant(
    pollutant_id,
    pollutant_name,
    measurement_unit
)

PollutantReading(
    record_id,
    pollutant_id,
    concentration
)
```

The composite-key relation `PollutantReading` contains only the attribute `concentration`, which depends on the complete key `(record_id, pollutant_id)`.

#### A4. Convert to Third Normal Form (3NF)

Remove transitive dependencies from the AQI record's location and source details. Store location and source descriptions in their own relations:

```text
MonitoringLocation(
    location_id,
    city_id,
    location_name,
    latitude,
    longitude
)

City(
    city_id,
    country_id,
    city_name,
    latitude,
    longitude
)

Country(
    country_id,
    country_name,
    country_code
)

Source(
    source_id,
    source_name,
    source_type,
    source_url
)
```

Now `AirQualityRecord` stores only the foreign keys `location_id` and `source_id`, rather than repeating location, city, country, and source names for every daily record.

The resulting relations are in BCNF as well, under the stated candidate keys and dependencies

### Example B – Forecast table containing repeated city and source details

#### B1. Unnormalized / initial flattened design

Imagine storing forecast rows in this single table:

```text
ForecastImport(
    forecast_id,
    city_id,
    city_name,
    country_id,
    country_name,
    source_id,
    source_name,
    target_date,
    retrieved_at,
    predicted_aqi,
    predicted_category
)
```

Assume the dependencies:

```text
forecast_id -> city_id, source_id, target_date, retrieved_at,
               predicted_aqi, predicted_category

city_id -> city_name, country_id
country_id -> country_name
source_id -> source_name
```

The city, country, and source descriptions are repeated for every forecast. There are transitive dependencies from `forecast_id` through `city_id` and `country_id`, and through `source_id`.

#### B2. First Normal Form (1NF)

All columns contain single atomic values, so this initial table is already in 1NF, provided no column contains a list or repeating group.

#### B3. Second Normal Form (2NF)

The primary key is the single attribute `forecast_id`, so there can be no partial dependency on a proper subset of that key. The table is therefore already in 2NF.

#### B4. Third Normal Form (3NF)

Remove the transitive dependencies by decomposing the table:

```text
AQIForecast(
    forecast_id,
    city_id,
    source_id,
    target_date,
    retrieved_at,
    predicted_aqi,
    predicted_category
)

City(
    city_id,
    country_id,
    city_name,
    latitude,
    longitude
)

Country(
    country_id,
    country_name,
    country_code
)

Source(
    source_id,
    source_name,
    source_type,
    source_url
)
```

The forecast table now references city and source using foreign keys rather than repeating their descriptive attributes.

The resulting relations are in BCNF under the listed dependencies because each determinant is a candidate key in its relation.

---



## 7. Intentional denormalization

**No intentional denormalization is included in the current logical relational schema.**

Some values may look derivable, but are retained for a specific reason:

- `aqi_category` is stored alongside `aqi_value` because the data provider may supply the category, and the category may depend on the AQI standard used by that provider. The application should record and apply a consistent standard.
- `predicted_category` is stored alongside `predicted_aqi` for the same reason: it is the category associated with the provider's forecast value.
- `PollutionAlert` stores `generated_at` and `is_read` because they describe the alert event and its user-facing state; they are not derivable from the AQI record alone.

These are not necessarily denormalization violations. If the project later decides that categories are always calculated using one fixed, documented set of thresholds, the category columns could instead be derived when queried. If performance testing later justifies caching city averages or latest AQI values, that would be an intentional physical-design denormalization and would require a clear refresh/consistency strategy.

---

## 9. Additional integrity rules not fully expressed by foreign keys

Some business rules involve more than one table and cannot be enforced by a simple foreign key:

1. An alert should be generated only when the triggering record's city is the same as the city in the associated `AlertRule`.
2. An alert should be generated only when the rule is active and the AQI exceeds its threshold.
3. A forecast should be retrieved according to the project's three-calendar-day scheduling rule.
4. A later forecast for an already stored `(city_id, target_date)` should not replace the first stored forecast.
5. The actual city-level AQI used in forecast analysis is a project-defined average of available monitoring-location AQI values for that city/date. It should be labelled as an analytical average, not necessarily an official city-wide AQI.

Enforce these rules through application logic, a carefully designed trigger, or scheduled database processes. The unique constraints prevent duplicate rows but do not, by themselves, enforce all the conditions above.

---

## 10. Summary of relations

The final relational design contains **11 tables**: 10 entity tables and one associative table.

```text
Country(
    country_id PK,
    country_name UQ,
    country_code UQ
)

City(
    city_id PK,
    country_id FK,
    city_name,
    latitude,
    longitude,
    UQ(country_id, city_name)
)

MonitoringLocation(
    location_id PK,
    city_id FK,
    location_name,
    latitude,
    longitude,
    UQ(city_id, location_name)
)

Source(
    source_id PK,
    source_name UQ,
    source_type,
    source_url
)

AirQualityRecord(
    record_id PK,
    location_id FK,
    source_id FK,
    record_date,
    aqi_value,
    aqi_category,
    UQ(location_id, record_date)
)

Pollutant(
    pollutant_id PK,
    pollutant_name UQ,
    measurement_unit
)

PollutantReading(
    record_id PK/FK,
    pollutant_id PK/FK,
    concentration
)

AQIForecast(
    forecast_id PK,
    city_id FK,
    source_id FK,
    target_date,
    retrieved_at,
    predicted_aqi,
    predicted_category,
    UQ(city_id, target_date)
)

app_user(
    user_id PK,
    full_name,
    email UQ,
    password_hash,
    created_at
)

AlertRule(
    rule_id PK,
    user_id FK -> app_user(user_id),
    city_id FK,
    threshold_aqi,
    is_active,
    created_at,
    UQ(user_id, city_id)
)

PollutionAlert(
    alert_id PK,
    rule_id FK,
    record_id FK,
    generated_at,
    is_read,
    UQ(rule_id, record_id)
)
```

**Table count:** 10 entity relations + 1 associative relation = 11 relations.
