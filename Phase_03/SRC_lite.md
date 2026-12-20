# Software Requirements Specification (SRS-lite)
## AirWatch: AQI Monitoring, Forecasting and Analysis System

**Date:** 30 November 2026  
**Database Management System:** PostgreSQL  
**Programming / Data Integration:** Python (planned)  

---

## 1. Introduction

### 1.1 Purpose

This document specifies the data-related requirements of AirWatch, an Air Quality Index (AQI) Monitoring, Forecasting and Analysis System. It defines the information the system will collect and store, and the operations the system must support. It also sets out the business rules that govern its data, and the requirements for keeping that data accurate, secure and consistent.

The document is meant to serve as a reference for the rest of the project. It will guide the database design, the ER diagram, the relational schema and the SQL implementation. It will also guide data integration and testing, so that every stage of the work stays consistent with the requirements described here.

### 1.2 Scope

AirWatch will collect air quality measurements and AQI forecasts from external data sources for selected cities and monitoring locations. It will maintain daily historical AQI records and store the concentrations of individual pollutants. It will also provide city-level forecasts, and support historical analysis and comparisons between cities.

The system will also let registered users configure pollution thresholds for selected cities. When a daily AQI measurement exceeds a user's configured threshold, the system will generate a pollution alert and store it.

Forecast accuracy analysis will be carried out through database queries. These queries will compare the stored forecasts with the actual daily AQI measurements for the corresponding cities and dates.

The following are outside the scope of the system. It will not develop its own AQI forecasting algorithm and will not use physical monitoring sensors. It will not send SMS or email notifications, and it will not guarantee worldwide air quality coverage.
### 1.3 Definitions

| Term | Definition |
| :--- | :--- |
| **AQI** | Air Quality Index, representing the level of air pollution. |
| **PM2.5** | Particulate matter with a diameter of 2.5 micrometres or less. |
| **PM10** | Particulate matter with a diameter of 10 micrometres or less. |
| **Monitoring Location** | A particular air quality monitoring station within a city. |
| **Air Quality Record** | A daily observation containing an AQI value for a monitoring location. |
| **Pollutant** | A substance monitored to assess air pollution, such as PM2.5 or CO. |
| **AQI Forecast** | A predicted AQI value for a city on a future target date. |
| **Alert Rule** | A threshold configured by a user for a particular city. |
| **Pollution Alert** | A record generated when an AQI measurement exceeds an alert rule's threshold. |
| **Data Source** | An external provider supplying air quality measurements or forecasts. |

### 1.4 Intended Audience
This document is intended for:
- The project group members responsible for database design and implementation.
- The course instructor and teaching assistant.
- Developers responsible for Python-based data collection and integration.
- Anyone reviewing or evaluating the AirWatch database system.

### 1.5 Problem Statement
Air pollution is a significant environmental and public health concern. However, air quality information is often distributed across different sources, making it difficult to maintain historical records, compare pollution levels between locations and examine future air quality conditions.

AirWatch aims to address this problem by collecting air quality measurements and forecasts from external providers and maintaining them in a centralized database. It will allow users to access current and historical AQI information, examine pollutant concentrations, compare cities, view future forecasts and receive alerts when configured pollution thresholds are exceeded.

### 1.6 Project Objectives
The main objectives are:
1. Maintain air quality information for selected cities and monitoring locations.
2. Store daily AQI records and individual pollutant concentrations.
3. Maintain historical air quality information for analysis.
4. Retrieve and preserve AQI forecasts for future dates.
5. Compare forecasted AQI with actual recorded values through SQL queries.
6. Allow comparisons between different cities.
7. Support user-defined pollution thresholds and generate corresponding alerts.

---

## 2. Stakeholders and User Classes

| Stakeholder / User Class | Role | Interaction with Data | Access Level |
| :--- | :--- | :--- | :--- |
| **General User** | Monitors air quality and views forecasts. | Retrieves AQI records, pollutant concentrations, historical information and forecasts. | Read-only access to public information. |
| **Registered User** | Uses AirWatch and configures pollution thresholds. | Reads air quality information, creates alert rules and views generated alerts. | Read access to public data and write/read access to their own alert rules and alerts. |



## 3. Data Collection and Sources

### 3.1 External Data Sources
AirWatch will primarily obtain its air quality measurements and forecasts through external APIs.

The APIs are expected to provide:
- Daily AQI values for selected cities or monitoring stations.
- Concentrations of individual pollutants, including PM2.5, PM10, CO, NO2, SO2 and O3.
- Future AQI forecasts for selected cities.
- Information identifying the source or monitoring station associated with the data, where available.

The final API provider will be selected after testing its coverage of the selected cities, availability of monitoring locations, pollutant information, forecast availability and API limitations.

### 3.2 User-Provided Data
Some information will be entered or maintained through the application or administrative scripts.

This may include:
- User registration information.
- User-defined AQI alert thresholds.
- Selected countries, cities and monitoring locations, if not automatically obtained from an external provider.
- Data source information.

### 3.3 Data Collection Method
The planned data collection process is:
1. Retrieve daily air quality measurements from an external API.
2. Validate the received information.
3. Associate each measurement with its monitoring location, date and data source.
4. Store the AQI value and available pollutant concentrations in Postgresql.
5. Retrieve AQI forecasts according to the project's fixed forecasting schedule.
6. Store the forecasts without replacing previously retained forecasts for the same city and target date.

No physical pollution-monitoring sensors will be developed for this project.

### 3.4 Domain Interview / Survey

- **Interview status:** Pending. No interview findings have been recorded yet.
- **Suggested interview participant:** An environmental science student, environmental science instructor, environmental researcher or person familiar with air quality monitoring.

**Interview summary to complete after conducting the interview:**

| Field | Details |
| :--- | :--- |
| **Interviewee** | [Name or role] |
| **Date** | [Interview date] |
| **Main findings** | [Summarize the responses] |
| **Requirements affected** | [Explain which AirWatch requirements were supported or changed] |

> The interview should be conducted with a real person. The findings must be added after the discussion rather than assumed.

---

## 4. Functional Requirements

The following requirements describe the operations AirWatch must support.

**Priority definitions:**
- **Must:** Essential functionality required for the project's main objectives.
- **Should:** Important functionality that should be implemented if possible.
- **Could:** Additional functionality that may be implemented depending on available time.

| ID | Functional Requirement | Priority |
| :--- | :--- | :--- |
| **FR-01** | The system shall maintain records of countries and their associated cities. | Must |
| **FR-02** | The system shall maintain monitoring locations and associate each location with its corresponding city. | Must |
| **FR-03** | The system shall maintain information about external data sources used to retrieve measurements and forecasts. | Must |
| **FR-04** | The system shall retrieve daily air quality measurements from external data sources for selected monitoring locations. | Must |
| **FR-05** | The system shall store the daily AQI value, AQI category and observation date for each monitoring location. | Must |
| **FR-06** | The system shall prevent more than one daily AQI record from being stored for the same monitoring location and date. | Must |
| **FR-07** | The system shall maintain a catalogue of monitored pollutants, including PM2.5, PM10, CO, NO2, SO2 and O3. | Must |
| **FR-08** | The system shall store individual pollutant concentrations associated with their corresponding daily air quality records. | Must |
| **FR-09** | The system shall preserve missing pollutant measurements as unavailable rather than treating them as zero. | Must |
| **FR-10** | The system shall allow users to retrieve the latest available daily AQI for a selected city and its monitoring locations. | Must |
| **FR-11** | The system shall allow users to retrieve historical AQI records for a selected city or monitoring location over a specified date range. | Must |
| **FR-12** | The system shall retrieve AQI forecasts from external data sources for selected cities. | Must |
| **FR-13** | The system shall retrieve the forecast for a target date three calendar days before that target date. | Must |
| **FR-14** | The system shall maintain only one forecast for each city and target date and shall not replace it with subsequently retrieved forecasts for the same target date. | Must |
| **FR-15** | The system shall store the target date, retrieval date, predicted AQI and predicted category for each forecast. | Must |
| **FR-16** | The system shall support forecast accuracy analysis by comparing predicted AQI values with actual AQI measurements for the corresponding city and date through database queries. | Should |
| **FR-17** | The system shall calculate the absolute error between predicted AQI and the derived actual city-level AQI during forecast accuracy analysis. | Should |
| **FR-18** | The system shall allow users to compare AQI values between selected cities. | Must |
| **FR-19** | The system shall allow users to create registered accounts and maintain their account information. | Must |
| **FR-20** | The system shall allow registered users to configure pollution alert thresholds for selected cities. | Must |
| **FR-21** | The system shall allow users to modify or deactivate their existing alert rules. | Must |
| **FR-22** | The system shall identify daily AQI records that exceed the configured thresholds of active alert rules and generate corresponding pollution alerts. | Must |
| **FR-23** | The system shall prevent duplicate alerts from being generated for the same alert rule and air quality record. | Must |
| **FR-24** | The system shall allow registered users to retrieve their generated pollution alerts and identify which alerts have been read. | Must |
| **FR-25** | The system shall associate each air quality record and forecast with its corresponding external data source. | Must |
| **FR-26** | The system shall allow historical pollutant concentrations to be retrieved for selected pollutants, locations and date ranges. | Should |
| **FR-27** | The system shall display or retrieve the date and source associated with air quality information so users can identify its origin and freshness. | Should |

> **Forecast accuracy clarification:** The actual city-level value used for comparison will be calculated from the daily AQI records of available monitoring locations within that city. The initial proposed method is the arithmetic average of the available station AQI values for the date. This is an analytical summary for the project, not necessarily an official city-wide AQI.
> 
> **Alert behavior:** The initial rule is that an alert is generated when any monitoring location within the selected city records a daily AQI greater than the user's threshold. Each generated alert will refer to the particular measurement that triggered it.

---

## 5. Data Requirements

### 5.1 Information to Be Stored
AirWatch will maintain the following major data objects:

| Data Object | Information to Be Stored |
| :--- | :--- |
| **Country** | Country identifier, country name and country code. |
| **City** | City identifier, city name, country association and approximate geographical coordinates. |
| **MonitoringLocation** | Location identifier, location name, city association and geographical coordinates. |
| **AirQualityRecord** | Record identifier, monitoring location, observation date, daily AQI value, AQI category and source. |
| **Pollutant** | Pollutant identifier, pollutant name and measurement unit. |
| **AQIForecast** | Forecast identifier, city, target date, retrieval date, predicted AQI, predicted category and source. |
| **Source** | Source identifier, provider name and source type. |
| **User** | User identifier, name, email, password hash and account information. |
| **AlertRule** | Rule identifier, user, selected city, threshold value and active status. |
| **PollutionAlert** | Alert identifier, associated rule, triggering air quality record, alert generation date and read status. |
| **PollutantReading relationship** | Concentration of a particular pollutant in a particular air quality record. |

> **ER diagram note:** `PollutantReading` is modeled as an M:N relationship between `AirQualityRecord` and `Pollutant`, with concentration as a relationship attribute. In the relational database, it will be implemented using an associative table.

### 5.2 Data Retention
The proposed retention policy is:
- Daily AQI records will be retained for at least three years.
- Historical pollutant concentrations will be retained for the same period as their corresponding AQI records.
- AQI forecasts will be retained for at least three years, including forecasts whose target dates have passed.
- Pollution alerts will be retained for at least three years.
- User account information will be retained while the account remains active, subject to the final account deletion policy.

The academic prototype will not automatically delete historical AQI records or forecasts during normal operation.

### 5.3 Expected Data Volume and Growth
The following is an initial planning estimate, not a confirmed API coverage figure.

**Assumptions:**
- 5 selected cities.
- Up to 3 monitoring locations per city.
- One daily AQI record per monitoring location.
- Up to 6 pollutant readings per air quality record.
- One forecast per city per target date.

| Data Type | Estimated Volume per Year |
| :--- | :--- |
| **Air quality records** | 5,475 |
| **Pollutant readings** | 32,850 |
| **AQI forecasts** | 1,825 |
| **User records** | Dependent on registration |
| **Alert rules** | Dependent on user configurations |
| **Pollution alerts** | Dependent on pollution levels and configured thresholds |

The data volume will increase as more cities, monitoring locations and historical dates are added. These estimates will be revised after selecting the API provider and finalizing the number of cities and stations.

### 5.4 Data Quality Rules
The following data quality rules will apply:
1. **Validity:** AQI values and pollutant concentrations must be valid numeric values and cannot be negative.
2. **Uniqueness:** Each monitoring location can have only one daily AQI record for a particular date.
3. **Forecast uniqueness:** Only one forecast can exist for a particular city and target date.
4. **Referential integrity:** Every air quality record must reference an existing monitoring location and source.
5. **Completeness:** Required identification, date and AQI fields must not be missing.
6. **Missing measurements:** Missing pollutant concentrations must not be represented as zero.
7. **Unit consistency:** Pollutant concentrations must use the correct measurement unit associated with each pollutant.
8. **Date consistency:** Observation dates and target dates must use the relevant city's local calendar date consistently.
9. **Source identification:** Each imported measurement and forecast must be associated with its provider.
10. **AQI consistency:** Measurements and forecasts used for comparison must follow a consistent AQI standard or be normalized to the selected standard.

---

## 6. Business Rules

Business rules define the conditions and restrictions that govern AirWatch's data.

| ID | Business Rule | Related Functional Requirements |
| :--- | :--- | :--- |
| **BR-01** | Each city shall belong to exactly one country, while a country may contain multiple cities. | FR-01 |
| **BR-02** | Each monitoring location shall belong to exactly one city, while a city may contain multiple monitoring locations. | FR-02 |
| **BR-03** | A monitoring location shall have at most one daily AQI record for a particular calendar date. | FR-05, FR-06 |
| **BR-04** | Each pollutant shall appear at most once in a particular air quality record. Its concentration shall be associated with that record and pollutant. | FR-07, FR-08, FR-09 |
| **BR-05** | Each forecast shall be associated with exactly one city and one target date. A city shall have at most one stored forecast for a particular target date. | FR-12, FR-14, FR-15 |
| **BR-06** | A forecast shall be retrieved three calendar days before its target date. A subsequently retrieved forecast for the same city and target date shall not replace the original. | FR-13, FR-14 |
| **BR-07** | Forecast accuracy analysis shall compare a forecast only with actual daily AQI information for the same city and target date. The actual city-level value shall initially be derived using the arithmetic average of available monitoring-location AQI values. | FR-16, FR-17 |
| **BR-08** | Each air quality record and forecast shall be associated with one identifiable data source. | FR-03, FR-25, FR-27 |
| **BR-09** | Each alert rule shall belong to exactly one user and apply to exactly one city. A user may configure alert rules for multiple cities. | FR-19, FR-20 |
| **BR-10** | Each user may maintain at most one active alert rule per city. Modifying a threshold shall update the existing rule rather than create a duplicate active rule. | FR-20, FR-21 |
| **BR-11** | An alert shall be generated when a daily AQI measurement from any monitoring location in the selected city is strictly greater than the active rule's threshold. | FR-22 |
| **BR-12** | The same alert rule and air quality record combination shall generate at most one pollution alert. | FR-23 |
| **BR-13** | Deactivated alert rules shall not generate new pollution alerts. | FR-21, FR-22 |
| **BR-14** | A user shall only be able to access and manage their own alert rules and generated alerts. | FR-19, FR-20, FR-24 |

---

## 7. Non-functional Requirements

These requirements concern the quality, reliability and management of stored data.

| ID | Category | Requirement |
| :--- | :--- | :--- |
| **NFR-01** | Performance | Common AQI searches by city and date range should return results within 2 seconds for a database containing up to 100,000 air quality records under the project's test environment. |
| **NFR-02** | Performance | Historical AQI queries and city comparisons should use appropriate database indexes to avoid unnecessary full-table scans where practical. |
| **NFR-03** | Integrity | Primary key and foreign key constraints shall be used to maintain valid relationships between stored records. |
| **NFR-04** | Consistency | The same AQI standard shall be used for measurements and forecasts included in analytical comparisons. |
| **NFR-05** | Consistency | Repeated imports of the same daily observation shall not create duplicate daily records. |
| **NFR-06** | Security | User passwords shall be stored as secure password hashes rather than plain text. |
| **NFR-07** | Security | Registered users shall only be allowed to retrieve or modify their own alert rules and alerts. |
| **NFR-08** | Security | Database access shall use appropriate user privileges, and application queries shall use parameterized statements where applicable. |
| **NFR-09** | Privacy | The system shall collect only the personal information necessary for user accounts and alert management. |
| **NFR-10** | Backup | Database backups shall be created at least weekly during development and before major schema changes. |
| **NFR-11** | Availability | The system shall retain previously collected data when an external API is unavailable. The absence of new data shall not cause existing historical records to be deleted. |
| **NFR-12** | Scalability | The database design shall support adding further cities, monitoring locations, users and historical records without requiring a fundamental redesign. |
| **NFR-13** | Auditability | The source and relevant retrieval date shall be retained for imported measurements and forecasts. |


---

## 8. Use Cases

### 8.1 Actors
The main actors are:
- General User / Guest
- Registered User
- External API Provider

### 8.3 Use Case List

| Use Case ID | Use Case | Primary Actor |
| :--- | :--- | :--- |
| **UC-01** | View Latest Daily AQI | General User |
| **UC-02** | View Historical AQI Records | General User |
| **UC-03** | View AQI Forecast | General User |
| **UC-04** | Compare Cities | General User |
| **UC-05** | Configure Pollution Alert Rule | Registered User |
| **UC-06** | View Generated Pollution Alerts | Registered User |
| **UC-07** | Import Daily AQI Measurements | Administrator / Data Collection Process |
| **UC-08** | Import AQI Forecasts | Administrator / Data Collection Process |
| **UC-09** | Analyze Forecast Accuracy | Administrator / Analyst |

### 8.4 Detailed Use Case Descriptions

#### UC-01: View Latest Daily AQI
- **Primary Actor:** General User / Registered User
- **Preconditions:**
  - AirWatch contains city and monitoring-location information.
  - At least one daily AQI record has been stored for the selected city.
- **Main Flow:**
  1. The user selects a city.
  2. The system retrieves the monitoring locations associated with that city.
  3. The system retrieves the latest available daily AQI records for those locations.
  4. The system retrieves the corresponding AQI categories and available pollutant concentrations.
  5. The system presents the retrieved information.
- **Alternate Flow:**
  - If no AQI record exists for the selected city, the system informs the user that no measurement is currently available.
  - If pollutant information is unavailable, the system displays the available AQI information without treating missing concentrations as zero.
- **Postcondition:**
  - The user has accessed the latest available AQI information.
  - No database records are modified.

#### UC-02: View Historical AQI Records
- **Primary Actor:** General User / Registered User
- **Preconditions:**
  - Historical AQI records are available in the database.
  - The user has selected a valid city or monitoring location.
- **Main Flow:**
  1. The user selects a city or monitoring location.
  2. The user specifies a date range.
  3. The system retrieves all matching daily AQI records.
  4. The system retrieves corresponding pollutant concentrations where available.
  5. The system returns the historical information for analysis.
- **Alternate Flow:**
  - If the selected date range contains no records, the system informs the user.
  - If pollutant concentrations are unavailable for certain dates, the system returns the available information without fabricating values.
- **Postcondition:**
  - Historical AQI information has been retrieved.
  - No database records are modified.

#### UC-03: View AQI Forecast
- **Primary Actor:** General User / Registered User
- **Preconditions:**
  - Forecast information has been retrieved and stored for the selected city and target date.
  - The forecast is associated with a valid data source.
- **Main Flow:**
  1. The user selects a city.
  2. The user selects a target date.
  3. The system searches for the corresponding stored forecast.
  4. The system retrieves the predicted AQI and category.
  5. The system returns the forecast and its retrieval information.
- **Alternate Flow:**
  - If no forecast exists for the selected date, the system informs the user that forecast information is unavailable.
  - If the external API is temporarily unavailable, the system continues to use previously stored forecasts.
- **Postcondition:**
  - The stored forecast information has been retrieved.
  - No existing forecast is replaced.

#### UC-05: Configure Pollution Alert Rule
- **Primary Actor:** Registered User
- **Preconditions:**
  - The user has a registered account and is authenticated.
  - The selected city exists in the database.
- **Main Flow:**
  1. The user selects a city.
  2. The user enters an AQI threshold.
  3. The system validates the threshold value.
  4. The system checks whether the user already has an active alert rule for that city.
  5. If a rule exists, the system updates its threshold; otherwise, it creates a new rule.
  6. The system stores the alert rule.
- **Alternate Flow:**
  - If the threshold is invalid or negative, the system rejects the input.
  - If the user is not authenticated, the system does not permit the creation or modification of alert rules.
- **Postcondition:**
  - The user's alert rule has been created or updated.
  - The rule can be evaluated when new daily AQI records are imported.

#### UC-06: View Generated Pollution Alerts
- **Primary Actor:** Registered User
- **Preconditions:**
  - The user is authenticated.
  - One or more pollution alerts have been generated for the user's alert rules.
- **Main Flow:**
  1. The user requests their pollution alerts.
  2. The system retrieves alerts associated with the user's alert rules.
  3. The system displays alert messages, generation dates and read statuses.
  4. The user may mark an alert as read.
  5. The system updates the corresponding read status.
- **Alternate Flow:**
  - If no alerts exist, the system informs the user that no pollution alerts are currently available.
  - If the requested alert belongs to another user, the system denies access.
- **Postcondition:**
  - The user has retrieved their alerts.
  - Any explicitly viewed and marked alerts have their read status updated.

#### UC-07: Import Daily AQI Measurements
- **Primary Actor:** Administrator / Data Collection Process
- **Preconditions:**
  - An external API provider is configured.
  - Internet connectivity is available.
  - The corresponding city and monitoring location exist in the database.
- **Main Flow:**
  1. The data collection process requests daily AQI information from the external API.
  2. The returned information is validated.
  3. The system identifies the corresponding monitoring location, date and source.
  4. If a daily record already exists, the system prevents a duplicate insertion.
- **Postcondition:**
  - Valid new daily measurements have been stored.
  - Any qualifying alerts have been generated without duplicates.

## 9. Assumptions, Constraints and Risks

### 9.1 Assumptions
1. External APIs will provide sufficient AQI information for the selected cities.
2. The selected data sources will provide identifiable daily measurements for monitoring locations, where station-level coverage is available.
3. The system will use a consistent AQI standard for its measurements and forecasts.
4. The system will maintain one daily AQI record per monitoring location.
5. The system will retrieve forecasts three calendar days before their respective target dates.
6. Forecast accuracy will be analyzed by comparing the forecast with a derived actual city-level value calculated from available monitoring-location records.
7. A registered user may configure an alert threshold for each selected city.
8. The project will use POstgreSQL as its primary database management system.

### 9.2 Constraints
1. The system depends on the availability, limitations and coverage of external APIs.
2. The project is limited to selected cities rather than worldwide coverage.
3. The system will not develop its own machine-learning or AQI forecasting algorithm.
4. The system will not use physical monitoring sensors.
5. The system will not send automated SMS, phone or email notifications.
6. The project must be completed within the course's semester-project schedule.
7. Forecasts for the same city and target date cannot be replaced by subsequent forecasts.

### 9.3 Risks and Mitigation

| Risk | Probability | Impact | Mitigation |
| :--- | :--- | :--- | :--- |
| External API does not provide sufficient coverage for selected Pakistani cities. | Medium | High | Test multiple providers before finalizing the data source and choose cities with available data. |
| Missing or inconsistent pollutant measurements. | High | Medium | Validate incoming data, preserve missing values correctly and avoid treating unavailable measurements as zero. |
| External API downtime or request limits. | Medium | High | Preserve previously collected information and handle failed requests without deleting historical data. |
| Forecast and actual measurement methodologies differ. | Medium | High | Use a consistent AQI standard, document the city-level aggregation method and clearly label the comparison as an analytical estimate. |
| Duplicate records or alerts caused by repeated data imports. | Medium | Medium | Use database uniqueness constraints and validation before inserting records. |

---

## 10. Traceability Matrix

The following table connects the functional requirements to the database objects and the planned verification methods. It will be updated as the ER diagram, relational schema and SQL implementation are completed.

| Requirement | Related Entity / Table / Query | Verification Method |
| :--- | :--- | :--- |
| **FR-01** | `Country`, `City` | Verify that cities reference valid countries. |
| **FR-02** | `City`, `MonitoringLocation` | Verify city-to-location relationships. |
| **FR-03** | `Source` | Insert and retrieve data source records. |
| **FR-04** | `AirQualityRecord`, `Source` | Test importing daily measurements. |
| **FR-05** | `AirQualityRecord` | Verify AQI value, category and date storage. |
| **FR-06** | `AirQualityRecord` | Test uniqueness of `location_id` and `record_date`. |
| **FR-07** | `Pollutant` | Verify the pollutant catalogue. |
| **FR-08** | `AirQualityRecord`, `Pollutant`, `PollutantReading` associative table | Insert and retrieve pollutant concentrations through the M:N relationship. |
| **FR-09** | `PollutantReading` | Test handling of missing concentrations. |
| **FR-10** | `City`, `MonitoringLocation`, `AirQualityRecord` | SQL query for latest daily AQI by city. |
| **FR-11** | `MonitoringLocation`, `AirQualityRecord` | SQL query using a date range. |
| **FR-12** | `AQIForecast`, `City`, `Source` | Test forecast retrieval and storage. |
| **FR-13** | `AQIForecast` | Test the three-day retrieval schedule. |
| **FR-14** | `AQIForecast` | Test uniqueness of `city_id` and `target_date` and ensure existing forecasts are not overwritten. |
| **FR-15** | `AQIForecast` | Verify forecast attributes and retrieval date. |
| **FR-16** | `AQIForecast`, `City`, `MonitoringLocation`, `AirQualityRecord` | SQL join for matching city and target date. |
| **FR-17** | `AQIForecast`, `AirQualityRecord` | SQL calculation of absolute forecast error. |
| **FR-18** | `City`, `MonitoringLocation`, `AirQualityRecord` | SQL queries comparing selected cities. |
| **FR-19** | `User` | Test user registration and account retrieval. |
| **FR-20** | `User`, `AlertRule`, `City` | Test creation of a city-specific alert rule. |
| **FR-21** | `AlertRule` | Test modifying and deactivating rules. |
| **FR-22** | `AlertRule`, `PollutionAlert`, `AirQualityRecord` | Test alert generation when AQI exceeds the threshold. |
| **FR-23** | `PollutionAlert` | Test uniqueness of `rule_id` and `record_id`. |
| **FR-24** | `User`, `AlertRule`, `PollutionAlert` | Test retrieval and read-status updates for the owning user. |
| **FR-25** | `Source`, `AirQualityRecord`, `AQIForecast` | Verify source associations. |
| **FR-26** | `Pollutant`, `PollutantReading`, `AirQualityRecord` | SQL query filtering pollutant readings by date and location. |
| **FR-27** | `Source`, `AirQualityRecord`, `AQIForecast` | Retrieve source and retrieval-date information. |

### 10.1 Business Rule Traceability

| Business Rule | Related FRs | Planned Enforcement |
| :--- | :--- | :--- |
| **BR-01** | FR-01 | Foreign key from `City` to `Country`. |
| **BR-02** | FR-02 | Foreign key from `MonitoringLocation` to `City`. |
| **BR-03** | FR-05, FR-06 | Unique constraint on `location_id` and `record_date`. |
| **BR-04** | FR-07, FR-08 | Unique `record_id` and `pollutant_id` combination in the associative table. |
| **BR-05** | FR-12, FR-14, FR-15 | Unique constraint on `city_id` and `target_date`. |
| **BR-06** | FR-13, FR-14 | Python scheduling and database validation. |
| **BR-07** | FR-16, FR-17 | SQL aggregation and forecast comparison query. |
| **BR-08** | FR-03, FR-25, FR-27 | Foreign keys to `Source`. |
| **BR-09** | FR-19, FR-20 | Foreign keys from `AlertRule` to `User` and `City`. |
| **BR-10** | FR-20, FR-21 | Unique active user-city rule enforced through application logic and database safeguards. |
| **BR-11** | FR-22 | Python threshold comparison logic. |
| **BR-12** | FR-23 | Unique constraint on `rule_id` and `record_id`. |
| **BR-13** | FR-21, FR-22 | Application check of `is_active`. |
| **BR-14** | FR-19, FR-20, FR-24 | User ownership validation in application queries. |

## 11. Supporting Software Engineering Artifacts

### 11.1 Project Plan
Project plan is the same as given in the document.
 Member 1 – Database | Member 2 – Data Integration and Testing | Joint Activities |
 | :--- | :--- | :--- |


### 11.2 Version Control
The group will maintain a shared GitHub repository containing:
- SRS and project proposal documents.
- ER diagrams and database design files.
- SQL scripts and sample data.
- Python API integration scripts.
- SQL analytical queries.
- Test cases and project documentation.

**Version control rules:**
1. Both members will be added as repository contributors.
2. Both members must make meaningful commits throughout the project.
3. Changes to database design and implementation will be committed regularly.
4. Important changes will have descriptive commit messages.
5. The repository will contain the latest version of project documentation and implementation files.

### 11.3 Change Log
The following initial design decisions have been recorded during requirements refinement.

| Version | Date | Change | Reason |
| :--- | :--- | :--- | :--- |
| **0.1** | 30 Nov 2026 | Initial SRS-lite draft. | Establish the project requirements. |
| **0.2** | 30 Nov 2026 | Changed air quality observations to daily records rather than multiple observations per day. | Simplify storage and maintain one AQI value per monitoring location per date. |
| **0.3** | 30 Nov 2026 | Modeled `PollutantReading` as an M:N relationship rather than a conceptual entity. | Concentration depends on both the air quality record and pollutant. |
| **0.4** | 30 Nov 2026 | Decided to calculate forecast accuracy through SQL queries rather than introduce a separate `ForecastAccuracy` entity. | The required values can be derived from existing records and forecasts. |
| **0.5** | 30 Nov 2026 | Retained registered users and pollution alert functionality in the project scope. | Support personalized city-specific pollution thresholds. |

> Further changes resulting from instructor feedback, API testing or implementation difficulties will be added here with their reasons.

### 11.4 Risk Register
The five major project risks and their mitigation strategies are documented in Section 9.3. The group will review these risks during development and update their probability, impact and mitigation status when necessary.

---

## 12. Final Project Scope Summary
AirWatch will be developed as a database-focused air quality monitoring and analysis system using PostgreSQL.

The core system will maintain geographical information, daily air quality records, pollutant concentrations, external data source information and city-level forecasts. It will support historical AQI queries, city comparisons and SQL-based forecast accuracy analysis.

Registered users will be able to configure pollution thresholds for selected cities and view generated alerts when measurements exceed those thresholds.

The project will rely on external data providers for measurements and forecasts rather than developing its own prediction algorithm or using physical monitoring sensors.

The primary focus will remain on database design, data integrity, meaningful relationships, SQL queries, data collection and analysis.
