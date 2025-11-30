import sys
import requests

def get_zip():
    zip_code = input("Enter your 5-digit US ZIP code: ").strip()
    if not (zip_code.isdigit() and len(zip_code) == 5):
        print("Invalid ZIP.")
        sys.exit(1)
    return zip_code


def zip_to_latlon(zip_code):
    """
    Use Zippopotam.us (public, no key) to convert ZIP → lat/lon.
    """
    url = f"https://api.zippopotam.us/us/{zip_code}"
    r = requests.get(url, timeout=10)

    if r.status_code != 200:
        print("ZIP not found.")
        sys.exit(1)

    data = r.json()
    place = data["places"][0]
    return float(place["latitude"]), float(place["longitude"]), place["place name"]


def get_weather(lat, lon):
    """
    Use National Weather Service API (no key required).
    """
    # First request: find the forecast URL for this lat/lon
    points_url = f"https://api.weather.gov/points/{lat},{lon}"
    r = requests.get(points_url, timeout=10, headers={"User-Agent": "weather-cli"})
    if r.status_code != 200:
        print("Weather service error.")
        sys.exit(1)

    points = r.json()
    forecast_url = points["properties"]["forecast"]

    # Second request: get the actual forecast
    r2 = requests.get(forecast_url, timeout=10, headers={"User-Agent": "weather-cli"})
    if r2.status_code != 200:
        print("Weather forecast unavailable.")
        sys.exit(1)

    forecast = r2.json()
    periods = forecast["properties"]["periods"]
    return periods[0]  # "current" period (Today/Tonight)


def main():
    zip_code = get_zip()
    lat, lon, city = zip_to_latlon(zip_code)
    period = get_weather(lat, lon)

    temp = period.get("temperature")
    unit = period.get("temperatureUnit")
    wind = period.get("windSpeed")
    short = period.get("shortForecast")
    detail = period.get("detailedForecast")

    print()
    print(f"Weather for {city} ({zip_code})")
    print("-" * 40)
    print(f"{short}")
    print(f"Temperature: {temp}°{unit}")
    print(f"Wind:        {wind}")
    print()
    print("Details:")
    print(detail)
    print()


if __name__ == "__main__":
    main()
