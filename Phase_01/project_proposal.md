#Project Proposal: AirWatch


##1. Group Information

Group Name: SELECT * FROM Winners

###Member1:
Name: Rana Muhammad Mohsin 

Roll Number: BCSF25M016 

Assigned Role: Database design, ERD, relational schema and SQL implementation

###Member2:
Name: Awais siddique

Roll Number: BCSF25M041

Assigned Role
API integration, data collection, Python scripting and testing

####GitHub Repository: 

##2. Project Overview and Problem Statement

AirWatch is an Air Quality Index (AQI) monitoring, forecasting and analysis system designed to provide information about air pollution in selected cities and monitoring locations.
Air pollution is a significant environmental and public health concern, yet air quality information is often scattered across different sources, making it difficult to maintain historical records, compare pollution levels between locations and evaluate expected future conditions. AirWatch aims to address this problem by collecting air quality measurements and forecasts from external data sources, storing them in a centralized database, and providing users with access to current AQI values, individual pollutant concentrations, historical pollution trends, city comparisons and future AQI forecasts.

##3. Stakeholders

The primary stakeholders of AirWatch include:

General Users: Individuals who want to monitor air quality, view historical pollution trends and check AQI forecasts for selected cities.

Registered Users: Users who may configure pollution thresholds for particular cities and view alerts when those thresholds are exceeded. (Subject to implementation.)

External Data Providers: APIs that supply air quality measurements and AQI forecasts to the system.



##4. Importance and Distinctiveness of the Project

Air pollution affects environmental quality and human health, making access to reliable air quality information important. AirWatch provides a centralized database for storing 
and analyzing air quality information across multiple cities and monitoring locations.

A distinguishing aspect of this project is it will record historical values of AQI as well as forecast values and it will allow the users to configure alert thresholds for their cties, if the AQI value crsses alert threshold set by the user then the system will generate alert record. The project will also support comparisons between cities and analysis
of individual pollutant concentrations.

##5. Sample Questions the Database Should Answer

The database should be capable of answering questions such as:

What is the latest available AQI and the concentration of individual pollutants at the monitoring locations of a selected city?

Which of the selected cities experienced the highest AQI during a specified period, and how did their pollution levels change over time?

How accurate were the AQI forecasts for a particular city and date when compared with the actual recorded AQI?

##6. Initial List of Possible Entities

The initial entities identified for the database include:

1.Country

2.City

3.MonitoringLocation

4.AirQualityRecord

5.Pollutant

6.AQIForecast

7.Source

8.User

9.AlertRule

10.PollutionAlert


7. Optional AI-Built Application Track

Current Plan: No 
The primary focus of AirWatch will be database design and implementation using PostgreSQL, external AQI data integration, historical data analysis and database queries..



