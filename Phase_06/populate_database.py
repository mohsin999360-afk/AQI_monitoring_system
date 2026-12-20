"""populate AirWatch with 10 Pakistani cities and 30 days of AQI data.

Default mode downloads model-derived air-quality data from the Open-Meteo Air
Quality API. It creates two nearby model-grid locations per city, 30 demo users,
60 alert rules, and alert rows for every historical AQI record above its rule's
threshold.


This script truncates all 11 database tables and restarts identity
sequences. It asks for the word RESET unless --yes is supplied.
"""

from __future__ import annotations

import argparse
import math
import os
import random
import sys
import time
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from statistics import fmean
from typing import Any
from zoneinfo import ZoneInfo

import psycopg2
import requests
from dotenv import load_dotenv


API_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
API_DOCS_URL = "https://open-meteo.com/en/docs/air-quality-api"
TIME_ZONE = ZoneInfo("Asia/Karachi")
HISTORICAL_DAYS = 30
FORECAST_OFFSET_DAYS = 3
LOCATIONS_PER_CITY = 2
USERS_TO_CREATE = 30
RULES_PER_USER = 2

# The first point is the approximate city centre. The second is a nearby
# coordinate used to obtain a second model-grid result. These are NOT claims
# that two physical government monitoring stations exist at these coordinates.
CITIES = [
    {"name": "Lahore", "latitude": 31.5204, "longitude": 74.3587},
    {"name": "Karachi", "latitude": 24.8607, "longitude": 67.0011},
    {"name": "Islamabad", "latitude": 33.6844, "longitude": 73.0479},
    {"name": "Rawalpindi", "latitude": 33.5651, "longitude": 73.0169},
    {"name": "Faisalabad", "latitude": 31.4504, "longitude": 73.1350},
    {"name": "Peshawar", "latitude": 34.0151, "longitude": 71.5249},
    {"name": "Quetta", "latitude": 30.1798, "longitude": 66.9750},
    {"name": "Multan", "latitude": 30.1575, "longitude": 71.5249},
    {"name": "Gujranwala", "latitude": 32.1877, "longitude": 74.1945},
    {"name": "Sialkot", "latitude": 32.4945, "longitude": 74.5229},
]

# API variable -> database pollutant name.
POLLUTANTS = {
    "pm2_5": "PM2.5",
    "pm10": "PM10",
    "carbon_monoxide": "CO",
    "nitrogen_dioxide": "NO2",
    "sulphur_dioxide": "SO2",
    "ozone": "O3",
}
HOURLY_VARIABLES = ["us_aqi", *POLLUTANTS.keys()]

# Units required by the existing Pollutant rows in Phase 6.
POLLUTANT_UNITS = {
    "PM2.5": "µg/m³",
    "PM10": "µg/m³",
    "CO": "mg/m³",
    "NO2": "µg/m³",
    "SO2": "µg/m³",
    "O3": "µg/m³",
}

# These are fictional demonstration accounts, not real people. The placeholder
# password hash deliberately does not permit application login.
DEMO_USERS = [
    ("AirWatch Demo User", "alerts.demo@example.com"),
    ("Ayesha Khan", "demo.user02@example.com"),
    ("Ali Ahmed", "demo.user03@example.com"),
    ("Fatima Hussain", "demo.user04@example.com"),
    ("Usman Malik", "demo.user05@example.com"),
    ("Hira Shah", "demo.user06@example.com"),
    ("Hamza Iqbal", "demo.user07@example.com"),
    ("Zainab Ali", "demo.user08@example.com"),
    ("Bilal Raza", "demo.user09@example.com"),
    ("Maryam Asif", "demo.user10@example.com"),
    ("Ahmed Farooq", "demo.user11@example.com"),
    ("Sana Tariq", "demo.user12@example.com"),
    ("Hassan Javed", "demo.user13@example.com"),
    ("Iqra Mahmood", "demo.user14@example.com"),
    ("Danish Akram", "demo.user15@example.com"),
    ("Laiba Noor", "demo.user16@example.com"),
    ("Omar Siddiqui", "demo.user17@example.com"),
    ("Maham Khalid", "demo.user18@example.com"),
    ("Saad Qureshi", "demo.user19@example.com"),
    ("Anaya Sheikh", "demo.user20@example.com"),
    ("Taha Abbasi", "demo.user21@example.com"),
    ("Eman Yousaf", "demo.user22@example.com"),
    ("Fahad Butt", "demo.user23@example.com"),
    ("Noor Fatima", "demo.user24@example.com"),
    ("Shahzaib Khan", "demo.user25@example.com"),
    ("Alina Rehman", "demo.user26@example.com"),
    ("Rafay Ahmed", "demo.user27@example.com"),
    ("Mehwish Ilyas", "demo.user28@example.com"),
    ("Kashif Mehmood", "demo.user29@example.com"),
    ("Zoya Imran", "demo.user30@example.com"),
]


def aqi_category(value: float) -> str:
    """Classify U.S. AQI using the bands documented by Open-Meteo."""
    if value <= 50:
        return "Good"
    if value <= 100:
        return "Moderate"
    if value <= 150:
        return "Unhealthy for Sensitive Groups"
    if value <= 200:
        return "Unhealthy"
    if value <= 300:
        return "Very Unhealthy"
    return "Hazardous"


def expected_dates(today: date) -> list[date]:
    """Return the 30 completed local dates immediately before today."""
    return [today - timedelta(days=n) for n in range(HISTORICAL_DAYS, 0, -1)]


def mean_non_null(values: list[Any]) -> float | None:
    cleaned = [float(value) for value in values if value is not None]
    return fmean(cleaned) if cleaned else None


def max_non_null(values: list[Any]) -> float | None:
    cleaned = [float(value) for value in values if value is not None]
    return max(cleaned) if cleaned else None


def location_requests_for_city(city: dict[str, Any]) -> list[dict[str, Any]]:
    """Return two nearby model query points for a city.

    The secondary coordinate is offset slightly northeast. Labels state that
    these are model-grid query points, not physical monitoring stations.
    """
    return [
        {
            "name": "City-centre model grid point",
            "latitude": city["latitude"],
            "longitude": city["longitude"],
        },
        {
            "name": "Secondary nearby model grid point",
            "latitude": city["latitude"] + 0.12,
            "longitude": city["longitude"] + 0.12,
        },
    ]


def request_location_data(
    city_name: str, location: dict[str, Any], today: date
) -> dict[str, Any]:
    """Fetch one location's hourly history and the city forecast from Open-Meteo."""
    params = {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "hourly": ",".join(HOURLY_VARIABLES),
        "timezone": "Asia/Karachi",
        "past_days": HISTORICAL_DAYS,
        "forecast_days": 5,
    }

    last_error: Exception | None = None
    payload: dict[str, Any] | None = None
    for attempt in range(1, 4):
        try:
            response = requests.get(API_URL, params=params, timeout=45)
            response.raise_for_status()
            payload = response.json()
            if payload.get("error"):
                raise RuntimeError(payload.get("reason", "API returned an error"))
            break
        except (requests.RequestException, ValueError, RuntimeError) as exc:
            last_error = exc
            if attempt < 3:
                time.sleep(attempt * 2)

    if payload is None:
        raise RuntimeError(
            f"API request failed for {city_name} / {location['name']}: {last_error}"
        )

    hourly = payload.get("hourly")
    if not isinstance(hourly, dict) or not hourly.get("time"):
        raise RuntimeError(f"No hourly data was returned for {city_name} / {location['name']}.")

    buckets: dict[date, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for index, timestamp in enumerate(hourly["time"]):
        day = date.fromisoformat(timestamp[:10])
        for variable in HOURLY_VARIABLES:
            values = hourly.get(variable, [])
            if index < len(values) and values[index] is not None:
                buckets[day][variable].append(float(values[index]))

    history: dict[date, dict[str, Any]] = {}
    missing_days: list[str] = []
    for day in expected_dates(today):
        day_values = buckets.get(day, {})
        day_aqi = max_non_null(day_values.get("us_aqi", []))
        if day_aqi is None:
            missing_days.append(day.isoformat())
            continue

        pollutant_averages: dict[str, float] = {}
        for variable, pollutant_name in POLLUTANTS.items():
            average = mean_non_null(day_values.get(variable, []))
            if average is None:
                continue
            # Open-Meteo reports CO in µg/m³; this project stores it in mg/m³.
            if pollutant_name == "CO":
                average /= 1000.0
            pollutant_averages[pollutant_name] = round(average, 4)

        history[day] = {
            "aqi": round(day_aqi, 2),
            "pollutants": pollutant_averages,
        }

    if missing_days:
        sample = ", ".join(missing_days[:5])
        raise RuntimeError(
            f"{city_name} / {location['name']} is missing AQI for "
            f"{len(missing_days)} of 30 completed days (e.g. {sample}). "
            "No database rows have been changed."
        )

    forecast_day = today + timedelta(days=FORECAST_OFFSET_DAYS)
    forecast_aqi = max_non_null(buckets.get(forecast_day, {}).get("us_aqi", []))
    if forecast_aqi is None:
        raise RuntimeError(
            f"No AQI forecast was returned for {city_name} on {forecast_day}. "
            "No database rows have been changed."
        )

    return {
        "location_name": location["name"],
        # Store the returned model-grid coordinates, which identify the model
        # point actually used by the API, rather than implying sensor precision.
        "grid_latitude": float(payload.get("latitude", location["latitude"])),
        "grid_longitude": float(payload.get("longitude", location["longitude"])),
        "history": history,
        "forecast_day": forecast_day,
        "forecast_aqi": round(forecast_aqi, 2),
    }


def fetch_all_api_data(today: date) -> dict[str, dict[str, Any]]:
    """Fetch and validate all 20 model points before any destructive DB operation."""
    result: dict[str, dict[str, Any]] = {}
    for city in CITIES:
        city_data: dict[str, Any] = {"locations": []}
        print(f"Downloading {HISTORICAL_DAYS} days for {city['name']}...")
        for location in location_requests_for_city(city):
            print(f"  {location['name']}...")
            location_data = request_location_data(city["name"], location, today)
            city_data["locations"].append(location_data)
            print(f"    Received {len(location_data['history'])} historical days.")
        # The forecast table is city-based (one forecast per city/date), so use
        # the city-centre model point for the single forecast row.
        city_data["forecast_day"] = city_data["locations"][0]["forecast_day"]
        city_data["forecast_aqi"] = city_data["locations"][0]["forecast_aqi"]
        result[city["name"]] = city_data
    return result


def create_synthetic_data(today: date) -> dict[str, dict[str, Any]]:
    """Create clearly labelled demo data for 2 model points in each city."""
    base_aqi = {
        "Lahore": 175, "Karachi": 105, "Islamabad": 78, "Rawalpindi": 95,
        "Faisalabad": 145, "Peshawar": 130, "Quetta": 82, "Multan": 135,
        "Gujranwala": 155, "Sialkot": 115,
    }
    dates = expected_dates(today)
    result: dict[str, dict[str, Any]] = {}

    for city_index, city in enumerate(CITIES):
        city_data: dict[str, Any] = {"locations": []}
        for location_index, location in enumerate(location_requests_for_city(city)):
            rng = random.Random(7300 + city_index * 10 + location_index)
            location_adjustment = 0.0 if location_index == 0 else 8.0
            history: dict[date, dict[str, Any]] = {}
            last_aqi = float(base_aqi[city["name"]]) + location_adjustment

            for day_index, day in enumerate(dates):
                seasonal_wave = 9.0 * math.sin(day_index / 4.5)
                weekend_adjustment = -5.0 if day.weekday() >= 5 else 0.0
                aqi = max(
                    15.0,
                    min(
                        320.0,
                        base_aqi[city["name"]] + location_adjustment
                        + seasonal_wave + weekend_adjustment + rng.uniform(-18, 18),
                    ),
                )
                aqi = round(aqi, 2)
                pm25 = round(max(3.0, aqi * 0.40 + rng.uniform(2, 8)), 2)
                pollutants = {
                    "PM2.5": pm25,
                    "PM10": round(max(pm25 * 1.25, aqi * 0.85 + rng.uniform(8, 22)), 2),
                    "CO": round(0.15 + aqi * 0.004 + rng.uniform(0.01, 0.08), 4),
                    "NO2": round(4.0 + aqi * 0.20 + rng.uniform(1, 6), 2),
                    "SO2": round(1.0 + aqi * 0.07 + rng.uniform(0.5, 3), 2),
                    "O3": round(8.0 + aqi * 0.22 + rng.uniform(2, 8), 2),
                }
                history[day] = {"aqi": aqi, "pollutants": pollutants}
                last_aqi = aqi

            forecast_day = today + timedelta(days=FORECAST_OFFSET_DAYS)
            forecast_aqi = round(max(10.0, min(320.0, last_aqi + rng.uniform(-12, 12))), 2)
            city_data["locations"].append(
                {
                    "location_name": location["name"],
                    "grid_latitude": location["latitude"],
                    "grid_longitude": location["longitude"],
                    "history": history,
                    "forecast_day": forecast_day,
                    "forecast_aqi": forecast_aqi,
                }
            )

        city_data["forecast_day"] = city_data["locations"][0]["forecast_day"]
        city_data["forecast_aqi"] = city_data["locations"][0]["forecast_aqi"]
        result[city["name"]] = city_data

    return result


def percentile_threshold(values: list[float], percentile: int) -> float:
    """Choose a city threshold that produces at least one genuine data breach."""
    ordered = sorted(float(value) for value in values)
    if not ordered:
        raise RuntimeError("Cannot create alert rules because a city has no AQI records.")

    index = int((percentile / 100.0) * (len(ordered) - 1))
    threshold = float(ordered[index])
    maximum = float(ordered[-1])

    # If many values tie at the selected percentile, move below the maximum.
    # This still uses a threshold derived from the data rather than inventing
    # AQI readings. A positive threshold is required by chk_threshold.
    if maximum <= threshold:
        if maximum <= 0:
            raise RuntimeError("AQI values are all zero; a positive threshold breach is impossible.")
        threshold = max(0.01, maximum - 0.01)

    if not any(value > threshold for value in ordered):
        raise RuntimeError("Could not derive a threshold that is exceeded by any AQI record.")

    return round(threshold, 2)


def create_demo_users(cur, run_time: datetime) -> list[int]:
    """Insert 30 fictional demo users with accounts created before alert rules."""
    user_ids: list[int] = []
    account_created_at = run_time - timedelta(days=90)
    for full_name, email in DEMO_USERS:
        cur.execute(
            """INSERT INTO app_user
               (full_name, email, password_hash, created_at)
               VALUES (%s, %s, %s, %s) RETURNING user_id""",
            (full_name, email, "DEMO_ONLY_NO_LOGIN", account_created_at),
        )
        user_ids.append(cur.fetchone()[0])
    return user_ids


def insert_seed_data(
    cur, data: dict[str, dict[str, Any]], source_mode: str, run_time: datetime
) -> dict[str, Any]:
    """Insert geography, 2 x 30 daily records per city, users, rules, and alerts."""
    cur.execute(
        "INSERT INTO Country (country_name, country_code) VALUES (%s, %s) RETURNING country_id",
        ("Pakistan", "PK"),
    )
    country_id = cur.fetchone()[0]

    # Create city rows and both monitoring/model locations for each city.
    city_ids: dict[str, int] = {}
    location_ids_by_city: dict[str, list[int]] = defaultdict(list)
    for city in CITIES:
        cur.execute(
            """INSERT INTO City (country_id, city_name, latitude, longitude)
               VALUES (%s, %s, %s, %s) RETURNING city_id""",
            (country_id, city["name"], city["latitude"], city["longitude"]),
        )
        city_id = cur.fetchone()[0]
        city_ids[city["name"]] = city_id

        for location_data in data[city["name"]]["locations"]:
            location_label = location_data["location_name"]
            if source_mode == "SAMPLE":
                location_label = location_label.replace("model grid point", "synthetic demo point")
            cur.execute(
                """INSERT INTO MonitoringLocation
                   (city_id, location_name, latitude, longitude)
                   VALUES (%s, %s, %s, %s) RETURNING location_id""",
                (
                    city_id,
                    location_label,
                    location_data["grid_latitude"],
                    location_data["grid_longitude"],
                ),
            )
            location_ids_by_city[city["name"]].append(cur.fetchone()[0])

    if source_mode == "API":
        source_name = "Open-Meteo Air Quality API"
        source_type = "API"
        source_url = API_URL
    else:
        source_name = "AirWatch Synthetic Demonstration Data"
        source_type = "SAMPLE"
        source_url = None

    # Exactly one source row is created for this data load.
    cur.execute(
        """INSERT INTO Source (source_name, source_type, source_url)
           VALUES (%s, %s, %s) RETURNING source_id""",
        (source_name, source_type, source_url),
    )
    source_id = cur.fetchone()[0]

    pollutant_ids: dict[str, int] = {}
    for pollutant_name, unit in POLLUTANT_UNITS.items():
        cur.execute(
            """INSERT INTO Pollutant (pollutant_name, measurement_unit)
               VALUES (%s, %s) RETURNING pollutant_id""",
            (pollutant_name, unit),
        )
        pollutant_ids[pollutant_name] = cur.fetchone()[0]

    user_ids = create_demo_users(cur, run_time)

    # Keep every record ID, date, and value for alert-rule creation.
    records_by_city: dict[str, list[tuple[int, date, float]]] = defaultdict(list)
    record_count = 0
    reading_count = 0

    for city in CITIES:
        city_name = city["name"]
        city_data = data[city_name]
        for location_index, location_data in enumerate(city_data["locations"]):
            location_id = location_ids_by_city[city_name][location_index]
            for record_day, values in sorted(location_data["history"].items()):
                aqi_value = float(values["aqi"])
                cur.execute(
                    """INSERT INTO AirQualityRecord
                       (location_id, source_id, record_date, aqi_value, aqi_category)
                       VALUES (%s, %s, %s, %s, %s) RETURNING record_id""",
                    (location_id, source_id, record_day, aqi_value, aqi_category(aqi_value)),
                )
                record_id = cur.fetchone()[0]
                record_count += 1
                records_by_city[city_name].append((record_id, record_day, aqi_value))

                for pollutant_name, concentration in values["pollutants"].items():
                    if pollutant_name not in pollutant_ids:
                        continue
                    cur.execute(
                        """INSERT INTO PollutantReading
                           (record_id, pollutant_id, concentration)
                           VALUES (%s, %s, %s)""",
                        (record_id, pollutant_ids[pollutant_name], concentration),
                    )
                    reading_count += 1

        forecast_day = city_data["forecast_day"]
        forecast_aqi = float(city_data["forecast_aqi"])
        cur.execute(
            """INSERT INTO AQIForecast
               (city_id, source_id, target_date, retrieved_at,
                predicted_aqi, predicted_category)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (
                city_ids[city_name], source_id, forecast_day, run_time,
                forecast_aqi, aqi_category(forecast_aqi),
            ),
        )

    # Give every demo user two rules for different cities. Since the schema has
    # UNIQUE(user_id, city_id), each user's two selected cities must be distinct.
    alert_rule_count = 0
    pollution_alert_count = 0
    alert_summaries: list[dict[str, Any]] = []
    created_at = run_time - timedelta(days=HISTORICAL_DAYS + 1)
    threshold_percentiles = [60, 65, 70, 75]

    for user_index, user_id in enumerate(user_ids):
        assigned_city_indexes = [
            (user_index % len(CITIES)),
            ((user_index + 5) % len(CITIES)),
        ]

        for rule_index, city_index in enumerate(assigned_city_indexes):
            city_name = CITIES[city_index]["name"]
            city_records = records_by_city[city_name]
            percentile = threshold_percentiles[(user_index + rule_index) % len(threshold_percentiles)]
            threshold = percentile_threshold(
                [record[2] for record in city_records], percentile
            )

            cur.execute(
                """INSERT INTO AlertRule
                   (user_id, city_id, threshold_aqi, is_active, created_at)
                   VALUES (%s, %s, %s, TRUE, %s) RETURNING rule_id""",
                (user_id, city_ids[city_name], threshold, created_at),
            )
            rule_id = cur.fetchone()[0]
            alert_rule_count += 1

            alert_rows = []
            for record_id, record_day, aqi_value in city_records:
                if aqi_value > threshold:
                    # Back-date the generated event to the same time-of-day on
                    # the AQI record's date. This simulates the alert being
                    # generated when that day's historical record was available.
                    days_ago = (run_time.date() - record_day).days
                    generated_at = run_time - timedelta(days=days_ago)
                    alert_rows.append((rule_id, record_id, generated_at, False))

            if not alert_rows:
                raise RuntimeError(
                    f"Rule {rule_id} for {city_name} was not exceeded by any AQI record."
                )

            cur.executemany(
                """INSERT INTO PollutionAlert
                   (rule_id, record_id, generated_at, is_read)
                   VALUES (%s, %s, %s, %s)""",
                alert_rows,
            )
            pollution_alert_count += len(alert_rows)
            alert_summaries.append(
                {
                    "rule_id": rule_id,
                    "city": city_name,
                    "threshold": threshold,
                    "alerts": len(alert_rows),
                }
            )

    # Database-level verification: all alerts must satisfy the active rule's
    # city and threshold, and must have been generated within the last 30 days.
    cur.execute(
        """SELECT COUNT(*)
           FROM PollutionAlert pa
           JOIN AlertRule ar ON ar.rule_id = pa.rule_id
           JOIN AirQualityRecord aq ON aq.record_id = pa.record_id
           JOIN MonitoringLocation ml ON ml.location_id = aq.location_id
           WHERE ar.is_active = TRUE
             AND ml.city_id = ar.city_id
             AND aq.aqi_value > ar.threshold_aqi
             AND pa.generated_at >= %s - INTERVAL '30 days'""",
        (run_time,),
    )
    verified_alert_count = cur.fetchone()[0]
    if verified_alert_count != pollution_alert_count or verified_alert_count < 1:
        raise RuntimeError(
            "Alert verification failed: expected "
            f"{pollution_alert_count}, verified {verified_alert_count}."
        )

    # Verify each city has at least two MonitoringLocation rows.
    cur.execute(
        """SELECT COUNT(*) FROM (
               SELECT city_id
               FROM MonitoringLocation
               GROUP BY city_id
               HAVING COUNT(*) >= %s
           ) city_location_counts""",
        (LOCATIONS_PER_CITY,),
    )
    cities_with_two_locations = cur.fetchone()[0]
    if cities_with_two_locations != len(CITIES):
        raise RuntimeError("Monitoring-location verification failed for one or more cities.")

    return {
        "countries": 1,
        "cities": len(CITIES),
        "monitoring_locations": len(CITIES) * LOCATIONS_PER_CITY,
        "sources": 1,
        "pollutants": len(POLLUTANTS),
        "historical_records": record_count,
        "pollutant_readings": reading_count,
        "forecasts": len(CITIES),
        "users": len(user_ids),
        "alert_rules": alert_rule_count,
        "pollution_alerts": verified_alert_count,
        "alert_summaries": alert_summaries,
    }


def reset_and_load(data: dict[str, dict[str, Any]], source_mode: str) -> dict[str, Any]:
    """Perform the complete reset and load in one PostgreSQL transaction."""
    run_time = datetime.now(TIME_ZONE)
    connection = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )

    try:
        with connection:
            with connection.cursor() as cur:
                # All 11 project tables. CASCADE clears dependent rows too.
                cur.execute(
                    """TRUNCATE TABLE
                       PollutionAlert,
                       AlertRule,
                       PollutantReading,
                       AQIForecast,
                       AirQualityRecord,
                       app_user,
                       MonitoringLocation,
                       Pollutant,
                       Source,
                       City,
                       Country
                       RESTART IDENTITY CASCADE"""
                )
                counts = insert_seed_data(cur, data, source_mode, run_time)
        return counts
    finally:
        connection.close()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Reset and populate the AirWatch PostgreSQL database."
    )
    parser.add_argument(
        "--synthetic",
        action="store_true",
        help="Use clearly labelled generated demo data instead of Open-Meteo.",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Skip the interactive RESET confirmation (use carefully).",
    )
    args = parser.parse_args()

    load_dotenv()
    required_env = ["DB_NAME", "DB_USER", "DB_PASSWORD"]
    missing_env = [key for key in required_env if not os.getenv(key)]
    if missing_env:
        print(
            "Missing database settings in .env: " + ", ".join(missing_env),
            file=sys.stderr,
        )
        return 2

    run_time = datetime.now(TIME_ZONE)
    today = run_time.date()
    try:
        if args.synthetic:
            source_mode = "SAMPLE"
            print("Building synthetic demonstration data; rows will be labelled SAMPLE.")
            data = create_synthetic_data(today)
        else:
            source_mode = "API"
            print(
                "Downloading and validating 30 days for 2 model points in each of 10 cities."
            )
            print("All API downloads finish before the database is reset.")
            data = fetch_all_api_data(today)
    except Exception as exc:
        print(f"Data preparation failed: {exc}", file=sys.stderr)
        if not args.synthetic:
            print(
                "The database has not been changed. For demo-only data, "
                "rerun with --synthetic.",
                file=sys.stderr,
            )
        return 1

    print("\nWARNING: the next step deletes all rows from all 11 AirWatch tables.")
    print(
        "It rebuilds 10 cities, 20 model locations, 30 users, 60 alert rules, "
        "and 30 days of AQI records."
    )
    if not args.yes:
        confirmation = input("Type RESET to continue: ").strip()
        if confirmation != "RESET":
            print("Cancelled. The database has not been changed.")
            return 0

    try:
        counts = reset_and_load(data, source_mode)
    except Exception as exc:
        print(
            f"Database load failed and the transaction was rolled back: {exc}",
            file=sys.stderr,
        )
        return 1

    print("\nAirWatch database successfully reset and populated.")
    for key in (
        "countries", "cities", "monitoring_locations", "sources", "pollutants",
        "historical_records", "pollutant_readings", "forecasts", "users",
        "alert_rules", "pollution_alerts",
    ):
        print(f"{key.replace('_', ' ').title():24s}: {counts[key]}")

    print("\nAlert-rule examples (one rule can generate multiple alerts):")
    for summary in counts["alert_summaries"][:10]:
        print(
            f"  Rule {summary['rule_id']:>3} | {summary['city']:<12} | "
            f"threshold > {summary['threshold']:>6} | "
            f"generated alerts: {summary['alerts']}"
        )
    if len(counts["alert_summaries"]) > 10:
        print(f"  ... plus {len(counts['alert_summaries']) - 10} more rules.")

    print("\nImportant data notes:")
    if source_mode == "API":
        print(f"  Data source: Open-Meteo Air Quality API ({API_DOCS_URL})")
        print("  Measurements: model-derived estimates, not physical sensor readings.")
        print("  Attribution: Open-Meteo and Copernicus Atmosphere Monitoring Service (CAMS).")
    else:
        print("  Data source: synthetic demonstration generator; do not present as real observations.")
    print("  Each city has two model-grid query locations, not two verified physical stations.")
    print("  All 30 users are fictional demo accounts; password_hash is DEMO_ONLY_NO_LOGIN.")
    print("  Alert generated_at values are back-dated to the corresponding historical record time.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
