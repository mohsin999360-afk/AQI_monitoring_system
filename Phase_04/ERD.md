# ERD 
## Link for ER diagram:https://drive.google.com/file/d/1_Vx5GyTj0QhNLupU4kSOQPSxvesBn25A/view?usp=sharing

## Design decisions and alternatives that we rejected:
*  Added pullutent as a seperate entity instead of having it as an attribute of AQI record
*  Added a country entity then a city entity so that quesries can be performed on the basis of both countries and cities. 
*  Instead of treating pullutantReading as a seperate entity, we treated is an a relationship between pulltant and AQI record entity with a relationship attribute concenteration.
