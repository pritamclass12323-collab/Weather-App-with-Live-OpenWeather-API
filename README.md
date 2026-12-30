# Weather App (Project 5 - Python Programming)

By Pritam Kumar

Shows the current temperature, humidity, condition, wind speed and a daily
forecast for a city, using the OpenWeather API.

## Setup

1. Sign up free at https://openweathermap.org and copy your API key.
2. In this folder, create a file named `.env` containing:

       OPENWEATHER_KEY=your_key_here

3. Install and run:

       pip install -r requirements.txt
       python weather.py

A new key can take up to a couple of hours to start working.

## How I protect the API key

The key is stored only in the `.env` file and read with `python-dotenv`. It is
not written in the code. `.env` is listed in `.gitignore`, so Git does not
upload it. If a key ever leaks, delete it and create a new one.

## Error handling

Messages are shown for an unknown city, a wrong key, network problems and other
API errors. Results are reused for 10 minutes to stay within the free limit.
