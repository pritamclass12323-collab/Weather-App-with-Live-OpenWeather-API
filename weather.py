# Project 5 - Weather App using the OpenWeather API

import os
import time
from datetime import datetime, timedelta, timezone

import requests
from dotenv import load_dotenv

FOLDER = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(FOLDER, ".env"))  # key is read from .env
API_KEY = os.getenv("OPENWEATHER_KEY")

BASE_URL = "https://api.openweathermap.org/data/2.5/"
CACHE_SECONDS = 600  # reuse a result for 10 minutes
cache = {}


def call_api(endpoint, city):
    """Call 'weather' or 'forecast'. Returns the JSON, or None if it failed."""
    saved_key = (endpoint, city.lower())
    if saved_key in cache and time.time() - cache[saved_key][0] < CACHE_SECONDS:
        return cache[saved_key][1]

    params = {"q": city, "appid": API_KEY, "units": "metric"}
    try:
        response = requests.get(BASE_URL + endpoint, params=params, timeout=10)
    except requests.exceptions.RequestException:
        print("Network problem. Check your internet connection.")
        return None

    if response.status_code == 404:
        print("City not found. Check the spelling.")
    elif response.status_code == 401:
        print("API key rejected. A new key can take a couple of hours to start.")
    elif response.status_code != 200:
        print("API error:", response.status_code)
    else:
        try:
            data = response.json()
        except ValueError:
            print("The server sent a reply that could not be read.")
            return None
        cache[saved_key] = (time.time(), data)
        return data
    return None


def get_description(entry):
    weather = entry.get("weather") or [{}]
    return weather[0].get("description", "not available")


def show_current(data):
    main = data.get("main", {})
    wind = data.get("wind", {})
    country = data.get("sys", {}).get("country", "")
    print(f"\n=== {data.get('name', 'Unknown')}, {country} ===")
    print(f"Temperature : {main.get('temp', 'N/A')} C")
    print(f"Feels like  : {main.get('feels_like', 'N/A')} C")
    print(f"Humidity    : {main.get('humidity', 'N/A')} %")
    print(f"Condition   : {get_description(data)}")
    print(f"Wind speed  : {wind.get('speed', 'N/A')} m/s")


def pick_daily(data):
    """The forecast has one entry every 3 hours.
    For each coming day, keep the entry closest to 12 noon (city time)."""
    city_zone = timezone(timedelta(seconds=data.get("city", {}).get("timezone", 0)))
    today = datetime.now(city_zone).date()
    days = {}
    for entry in data.get("list", []):
        if "dt" not in entry:
            continue
        when = datetime.fromtimestamp(entry["dt"], city_zone)
        if when.date() <= today:
            continue
        gap = abs(when.hour - 12)
        if when.date() not in days or gap < days[when.date()][0]:
            days[when.date()] = (gap, entry)
    return [(day, days[day][1]) for day in sorted(days)]


def show_forecast(data):
    print("\nForecast")
    print(f"{'Date':<14}{'Temp (C)':<10}Condition")
    print("-" * 44)
    for day, entry in pick_daily(data):
        temp = entry.get("main", {}).get("temp", "N/A")
        print(f"{day.strftime('%a %d %b'):<14}{temp:<10}{get_description(entry)}")


def main():
    if not API_KEY:
        print("No API key found. Create a .env file (see README.md).")
        return

    print("--- Weather App ---")
    while True:
        city = input("\nEnter city (press Enter to quit): ").strip()
        if not city:
            print("Goodbye!")
            break
        current = call_api("weather", city)
        if current is None:
            continue
        show_current(current)
        forecast = call_api("forecast", city)
        if forecast:
            show_forecast(forecast)


if __name__ == "__main__":
    main()
