# Project Proposal: AirWatch

## 1. Group Information

**Group Name:** G-23

### Member 1
**Name:** Rana Muhammad Mohsin
**Roll Number:** BCSF25M016


### Member 2
**Name:** Awais Siddique
**Roll Number:** BCSF25M041

**GitHub Repository:** https://github.com/mohsin999360-afk/AQI_monitoring_system

## 2. Project Overview and Problem Statement

AirWatch is an Air Quality Index (AQI) system designed to monitor, forecast and analyze air pollution in selected cities and at specific monitoring locations within those cities. Its purpose is to give people clear, organized information about the quality of the air around them.

Air pollution is a serious environmental concern and a major threat to public health. Even so, air quality information is usually scattered across many different sources. This makes it difficult to maintain historical records, to compare pollution levels between different locations, and to judge what air quality conditions are likely to be in the future.

AirWatch addresses this problem by collecting air quality measurements and forecasts from external data sources and storing them together in one centralized database. Through this database, users can access current AQI values, the concentrations of individual pollutants, historical pollution trends, comparisons between cities and forecasts of future AQI values.

## 3. Stakeholders

The primary stakeholders of AirWatch are the following:

- **General Users:** Individuals who want to keep track of air quality, look at historical pollution trends and check AQI forecasts for the cities they are interested in.
- **Registered Users:** Users who have an account and can set pollution thresholds for particular cities. They can then view alerts whenever those thresholds are exceeded. This feature is subject to implementation.
- **External Data Providers:** The APIs that supply the air quality measurements and AQI forecasts on which the system depends.

## 4. Importance and Distinctiveness of the Project

Air pollution damages both the environment and human health, which makes access to reliable air quality information important. AirWatch provides one central database for storing and analyzing air quality information across multiple cities and multiple monitoring locations.

Several features make this project distinctive:

- It records historical AQI values as well as forecast values, so past and expected air quality can be studied together.
- It lets users configure alert thresholds for their chosen cities. If the AQI value goes above the threshold a user has set, the system generates an alert record.
- It supports comparisons between cities.
- It supports analysis of the concentrations of individual pollutants.

## 5. Sample Questions the Database Should Answer

The database should be able to answer questions such as the following:

- What is the latest available AQI, and what are the concentrations of the individual pollutants, at the monitoring locations of a selected city?
- Which of the selected cities experienced the highest AQI during a specified period, and how did their pollution levels change over time?
- How accurate were the AQI forecasts for a particular city and date when compared with the actual recorded AQI?

## 6. Initial List of Possible Entities

The entities initially identified for the database are listed below:

1. Country
2. City
3. MonitoringLocation
4. AirQualityRecord
5. Pollutant
6. AQIForecast
7. Source
8. User
9. AlertRule
10. PollutionAlert

## 7. Optional AI-Built Application Track

**Current Plan:** No

The primary focus of AirWatch is database design and implementation using PostgreSQL. The project also covers integration of external AQI data, analysis of historical data and the writing of database queries.
