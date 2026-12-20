# ERD 
## Link for ER diagram:https://drive.google.com/file/d/15PFxrhVrnO5BofLcSlShnpdCDZJmWXlJ/view?usp=sharing

## Design decisions and alternatives that we rejected

* We added Pollutant as a separate entity instead of storing it as an attribute of AirQualityRecord.
* We added a Country entity and a City entity so that queries can be performed on the basis of both countries and cities.
* Instead of treating PollutantReading as a separate entity, we treated it as a relationship between the Pollutant and AirQualityRecord entities, with `concentration` as a relationship attribute.
