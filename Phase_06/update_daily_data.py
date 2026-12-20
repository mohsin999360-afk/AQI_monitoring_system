"""Append the latest completed day's AQI data to the existing AirWatch database.

This script DOES NOT reset, truncate, or delete any table.

Default behaviour (Pakistan time):
- fetches the previous completed calendar day for every existing MonitoringLocation
- inserts one AirQualityRecord per location/day, if it does not already exist
- inserts the six pollutant readings (where available) without duplicating them
- evaluates every active AlertRule for that location's city
- creates one PollutionAlert per breached rule + AQI record
- inserts the forecast for today + 3 days, without replacing an existing forecast


Required .env variables: DB_NAME, DB_USER, DB_PASSWORD
Optional: DB_HOST (default localhost), DB_PORT (default 5432)
"""

from __future__ import annotations

import os
import sys
import time
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import fmean
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import psycopg2
import requests
from dotenv import load_dotenv


API_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
API_DOCS_URL = "https://open-meteo.com/en/docs/air-quality-api"
TIME_ZONE_NAME = "Asia/Karachi"
FORECAST_OFFSET_DAYS = 3

# These names must match the 10 cities created by populate_database.py.
EXPECTED_CITIES = {
    "Lahore",
    "Karachi",
    "Islamabad",
    "Rawalpindi",
    "Faisalabad",
    "Peshawar",
    "Quetta",
    "Multan",
    "Gujranwala",
    "Sialkot",
}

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


def get_timezone() -> ZoneInfo:
    try:
        return ZoneInfo(TIME_ZONE_NAME)
    except ZoneInfoNotFoundError as exc:
        raise RuntimeError(
            "The Asia/Karachi timezone database is missing. Install it with: "
            "python -m pip install tzdata"
        ) from exc


def get_db_connection():
    """Create a PostgreSQL connection from the Phase_6 .env file."""
    required = ["DB_NAME", "DB_USER", "DB_PASSWORD"]
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise RuntimeError(
            "Missing database settings in .env: " + ", ".join(missing)
        )

    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )


def aqi_category(value: float) -> str:
    """Return the U.S. AQI category used by this AirWatch project."""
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


def fetch_location_day(
    session: requests.Session,
    location: dict[str, Any],
    record_day: date,
    forecast_day: date,
) -> dict[str, Any]:
    """Fetch and aggregate yesterday's AQI/pollutants and the 3-day forecast."""
    params = {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "hourly": ",".join(HOURLY_VARIABLES),
        "timezone": TIME_ZONE_NAME,
        # Two past days is sufficient to include yesterday with today's data.
        "past_days": 2,
        "forecast_days": 5,
    }

    last_error: Exception | None = None
    payload: dict[str, Any] | None = None
    for attempt in range(1, 4):
        try:
            response = session.get(API_URL, params=params, timeout=45)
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
            f"API request failed for {location['city_name']} / "
            f"{location['location_name']}: {last_error}"
        )

    hourly = payload.get("hourly")
    if not isinstance(hourly, dict) or not hourly.get("time"):
        raise RuntimeError(
            f"No hourly data returned for {location['city_name']} / "
            f"{location['location_name']}"
        )

    values_by_day: dict[date, dict[str, list[float]]] = defaultdict(
        lambda: defaultdict(list)
    )
    timestamps = hourly["time"]
    for index, timestamp in enumerate(timestamps):
        timestamp_day = date.fromisoformat(timestamp[:10])
        for variable in HOURLY_VARIABLES:
            series = hourly.get(variable, [])
            if index < len(series) and series[index] is not None:
                values_by_day[timestamp_day][variable].append(float(series[index]))

    target_values = values_by_day.get(record_day, {})
    aqi_values = target_values.get("us_aqi", [])
    if not aqi_values:
        raise RuntimeError(
            f"No completed-day U.S. AQI data for {location['city_name']} / "
            f"{location['location_name']} on {record_day}. No database rows were changed."
        )

    # The system's daily AQI record stores the maximum daily US AQI.
    daily_aqi = round(max(aqi_values), 2)
    daily_pollutants: dict[str, float] = {}

    for api_variable, pollutant_name in POLLUTANTS.items():
        observations = target_values.get(api_variable, [])
        if not observations:
            raise RuntimeError(
                f"Missing {api_variable} data for {location['city_name']} / "
                f"{location['location_name']} on {record_day}. "
                "No database rows were changed."
            )

        daily_average = fmean(observations)
        # Open-Meteo returns CO in micrograms/m3; Phase 6 stores CO in mg/m3.
        if pollutant_name == "CO":
            daily_average /= 1000.0
        daily_pollutants[pollutant_name] = round(daily_average, 4)

    forecast_values = values_by_day.get(forecast_day, {}).get("us_aqi", [])
    forecast_aqi = round(max(forecast_values), 2) if forecast_values else None

    return {
        "aqi": daily_aqi,
        "pollutants": daily_pollutants,
        "forecast_aqi": forecast_aqi,
        "api_grid_latitude": float(payload.get("latitude", location["latitude"])),
        "api_grid_longitude": float(payload.get("longitude", location["longitude"])),
    }


def load_existing_setup() -> tuple[list[dict[str, Any]], dict[str, int], dict[str, int]]:
    """Read current locations, the one Open-Meteo source, and pollutant IDs."""
    connection = get_db_connection()
    try:
        with connection.cursor() as cur:
            cur.execute(
                """SELECT
                       ml.location_id,
                       ml.location_name,
                       ml.latitude,
                       ml.longitude,
                       c.city_id,
                       c.city_name
                   FROM MonitoringLocation ml
                   JOIN City c ON c.city_id = ml.city_id
                   JOIN Country co ON co.country_id = c.country_id
                   WHERE co.country_code = 'PK'
                     AND c.city_name = ANY(%s)
                   ORDER BY c.city_name, ml.location_id""",
                (sorted(EXPECTED_CITIES),),
            )
            rows = cur.fetchall()

            locations: list[dict[str, Any]] = []
            location_counts: dict[str, int] = defaultdict(int)
            city_ids: dict[str, int] = {}
            for location_id, location_name, latitude, longitude, city_id, city_name in rows:
                locations.append(
                    {
                        "location_id": location_id,
                        "location_name": location_name,
                        "latitude": float(latitude),
                        "longitude": float(longitude),
                        "city_id": city_id,
                        "city_name": city_name,
                    }
                )
                location_counts[city_name] += 1
                city_ids[city_name] = city_id

            missing_cities = EXPECTED_CITIES - set(city_ids)
            if missing_cities:
                raise RuntimeError(
                    "These expected Pakistani cities are missing from the database: "
                    + ", ".join(sorted(missing_cities))
                )

            cities_with_too_few_locations = [
                name for name in sorted(EXPECTED_CITIES) if location_counts[name] < 2
            ]
            if cities_with_too_few_locations:
                raise RuntimeError(
                    "At least two MonitoringLocation rows are required for every city. "
                    "Missing/insufficient locations: "
                    + ", ".join(cities_with_too_few_locations)
                )

            cur.execute("SELECT COUNT(*) FROM Source")
            source_count = cur.fetchone()[0]
            if source_count != 1:
                raise RuntimeError(
                    f"Expected exactly one Source row, but found {source_count}. "
                    "Keep the database configured to use Open-Meteo as its single source."
                )

            cur.execute(
                """SELECT source_id
                   FROM Source
                   WHERE source_name = %s""",
                ("Open-Meteo Air Quality API",),
            )
            source_row = cur.fetchone()
            if source_row is None:
                raise RuntimeError(
                    "The only Source row is not Open-Meteo. Run populate_database.py first."
                )
            source_id = source_row[0]

            cur.execute("SELECT pollutant_id, pollutant_name FROM Pollutant")
            pollutant_ids = {name: pollutant_id for pollutant_id, name in cur.fetchall()}
            missing_pollutants = set(POLLUTANTS.values()) - set(pollutant_ids)
            if missing_pollutants:
                raise RuntimeError(
                    "These pollutant rows are missing from Pollutant: "
                    + ", ".join(sorted(missing_pollutants))
                )

            # Return the source ID under a reserved dictionary key separately
            # from city IDs, so callers cannot confuse the identifiers.
            city_ids["__source_id__"] = source_id
            return locations, city_ids, pollutant_ids
    finally:
        connection.close()


def write_daily_data(
    locations: list[dict[str, Any]],
    city_ids: dict[str, int],
    pollutant_ids: dict[str, int],
    fetched: dict[int, dict[str, Any]],
    record_day: date,
    forecast_day: date,
    run_time: datetime,
) -> dict[str, int]:
    """Insert daily records, pollutant readings, forecasts, and applicable alerts."""
    source_id = city_ids["__source_id__"]
    connection = get_db_connection()
    inserted_records = 0
    existing_records = 0
    inserted_readings = 0
    inserted_alerts = 0
    inserted_forecasts = 0
    existing_forecasts = 0

    try:
        # The entire database write is atomic. If any insert fails, everything
        # from this run is rolled back; no partial daily batch remains.
        with connection:
            with connection.cursor() as cur:
                # Insert (or find) one daily AQI record for every model location.
                for location in locations:
                    location_id = location["location_id"]
                    city_id = location["city_id"]
                    values = fetched[location_id]
                    aqi_value = values["aqi"]

                    cur.execute(
                        """INSERT INTO AirQualityRecord
                               (location_id, source_id, record_date, aqi_value, aqi_category)
                           VALUES (%s, %s, %s, %s, %s)
                           ON CONFLICT (location_id, record_date) DO NOTHING
                           RETURNING record_id""",
                        (location_id, source_id, record_day, aqi_value, aqi_category(aqi_value)),
                    )
                    record_row = cur.fetchone()
                    if record_row:
                        record_id = record_row[0]
                        inserted_records += 1
                    else:
                        cur.execute(
                            """SELECT record_id, aqi_value
                               FROM AirQualityRecord
                               WHERE location_id = %s AND record_date = %s""",
                            (location_id, record_day),
                        )
                        existing = cur.fetchone()
                        if existing is None:
                            raise RuntimeError(
                                f"Could not find daily record for location {location_id}."
                            )
                        record_id = existing[0]
                        existing_records += 1
                        # Do not silently replace a daily AQI record after it has
                        # been committed. Existing data remains the canonical snapshot.

                    for pollutant_name, concentration in values["pollutants"].items():
                        cur.execute(
                            """INSERT INTO PollutantReading
                                   (record_id, pollutant_id, concentration)
                               VALUES (%s, %s, %s)
                               ON CONFLICT (record_id, pollutant_id) DO NOTHING""",
                            (record_id, pollutant_ids[pollutant_name], concentration),
                        )
                        inserted_readings += cur.rowcount

                    # Each active rule is city-specific. Different users may
                    # have different thresholds for the same city. A separate
                    # alert is created for every rule breached by this record.
                    cur.execute(
                        """INSERT INTO PollutionAlert
                               (rule_id, record_id, generated_at, is_read)
                           SELECT ar.rule_id, aq.record_id, %s, FALSE
                           FROM AlertRule ar
                           JOIN AirQualityRecord aq ON aq.record_id = %s
                           WHERE ar.city_id = %s
                             AND ar.is_active = TRUE
                             AND aq.aqi_value > ar.threshold_aqi
                           ON CONFLICT (rule_id, record_id) DO NOTHING""",
                        (run_time, record_id, city_id),
                    )
                    inserted_alerts += cur.rowcount

                # The forecast table is city-based. Use the first (city-centre)
                # location per city, and never overwrite a forecast already
                # retrieved for this city/target date.
                primary_location_by_city: dict[str, dict[str, Any]] = {}
                for location in locations:
                    city_name = location["city_name"]
                    if city_name not in primary_location_by_city:
                        primary_location_by_city[city_name] = location

                for city_name, primary_location in primary_location_by_city.items():
                    forecast_aqi = fetched[primary_location["location_id"]]["forecast_aqi"]
                    if forecast_aqi is None:
                        # Forecast data is supplementary to daily ingestion. If
                        # unavailable for a city, skip it and still store the
                        # complete historical-day batch.
                        print(f"WARNING: no AQI forecast for {city_name} on {forecast_day}; skipped.")
                        continue

                    cur.execute(
                        """INSERT INTO AQIForecast
                               (city_id, source_id, target_date, retrieved_at,
                                predicted_aqi, predicted_category)
                           VALUES (%s, %s, %s, %s, %s, %s)
                           ON CONFLICT (city_id, target_date) DO NOTHING
                           RETURNING forecast_id""",
                        (
                            primary_location["city_id"],
                            source_id,
                            forecast_day,
                            run_time,
                            forecast_aqi,
                            aqi_category(forecast_aqi),
                        ),
                    )
                    if cur.fetchone():
                        inserted_forecasts += 1
                    else:
                        existing_forecasts += 1

        return {
            "daily_records_inserted": inserted_records,
            "daily_records_already_present": existing_records,
            "pollutant_readings_inserted": inserted_readings,
            "alerts_inserted": inserted_alerts,
            "forecasts_inserted": inserted_forecasts,
            "forecasts_already_present": existing_forecasts,
        }
    finally:
        connection.close()


def main() -> int:
    # Load .env from the folder containing this script, not from the terminal's
    # current working directory.
    load_dotenv(Path(__file__).resolve().parent / ".env")

    try:
        timezone = get_timezone()
        now_local = datetime.now(timezone)
        today_local = now_local.date()
        record_day = today_local - timedelta(days=1)  # only a completed day
        forecast_day = today_local + timedelta(days=FORECAST_OFFSET_DAYS)
        run_time = now_local

        print("AirWatch daily data update")
        print(f"Pakistan date/time : {now_local.isoformat(timespec='seconds')}")
        print(f"AQI record date    : {record_day}")
        print(f"Forecast target    : {forecast_day}")
        print("This script appends data only; it does NOT reset or delete tables.\n")

        locations, city_ids, pollutant_ids = load_existing_setup()
        print(
            f"Found {len(EXPECTED_CITIES)} cities and {len(locations)} monitoring/model locations."
        )

        # Fetch and validate every location before writing anything to PostgreSQL.
        fetched: dict[int, dict[str, Any]] = {}
        with requests.Session() as session:
            for index, location in enumerate(locations, start=1):
                label = (
                    f"{location['city_name']} - {location['location_name']} "
                    f"({index}/{len(locations)})"
                )
                print(f"Downloading {label} ...")
                fetched[location["location_id"]] = fetch_location_day(
                    session, location, record_day, forecast_day
                )
                print(
                    f"  {record_day}: AQI {fetched[location['location_id']]['aqi']}"
                )

        counts = write_daily_data(
            locations=locations,
            city_ids=city_ids,
            pollutant_ids=pollutant_ids,
            fetched=fetched,
            record_day=record_day,
            forecast_day=forecast_day,
            run_time=run_time,
        )

        print("\nDaily update completed successfully.")
        for label, key in [
            ("New AQI records", "daily_records_inserted"),
            ("AQI records already present", "daily_records_already_present"),
            ("New pollutant readings", "pollutant_readings_inserted"),
            ("New pollution alerts", "alerts_inserted"),
            ("New forecasts", "forecasts_inserted"),
            ("Forecasts already present", "forecasts_already_present"),
        ]:
            print(f"{label:30s}: {counts[key]}")

        print(
            "\nData source: Open-Meteo Air Quality API. "
            "Attribution: Open-Meteo and Copernicus Atmosphere Monitoring Service (CAMS)."
        )
        print(f"API documentation: {API_DOCS_URL}")
        if counts["daily_records_inserted"] == 0:
            print(
                "\nNo new AQI records were inserted. The target date may already exist "
                "(for example, it was included in the initial 30-day load)."
            )
        return 0

    except Exception as exc:
        print(f"\nDaily update failed: {exc}", file=sys.stderr)
        print("No partial database batch was committed.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
