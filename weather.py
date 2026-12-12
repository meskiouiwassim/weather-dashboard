"""
Is it going to rain - a 7-day weather forecast chart.

Gets the forecast from Open-Meteo (free, no API key needed),
prints it, and saves a chart to forecast.png.

Run:
    python weather.py              # Como by default
    python weather.py "Como, Italy"
    python weather.py Milan
    python weather.py "New York"
"""

import json
import sys
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
CHART_FILE = Path(__file__).parent / "forecast.png"


def get_json(url, params):
    """Call a web API and return the JSON response as a Python dict."""
    full_url = f"{url}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(full_url, timeout=10) as response:
        return json.load(response)


def pick_place(results, name, country=""):
    """Choose the best match from the search results.

    The API sorts by population, so searching "Como" puts Comoros (the
    country) first. We prefer places whose name matches exactly, and
    the country too if one was given, like "Como, Italy".
    """
    def matches(place):
        same_name = place["name"].lower() == name.lower()
        same_country = country.lower() in place.get("country", "").lower()
        return same_name and same_country

    exact = [p for p in results if matches(p)]
    return exact[0] if exact else results[0]


def find_city(query):
    """Turn "City" or "City, Country" into (display name, latitude, longitude)."""
    name, _, country = (part.strip() for part in query.partition(","))
    data = get_json(GEOCODE_URL, {"name": name, "count": 10, "language": "en"})
    if not data.get("results"):
        raise ValueError(f"Couldn't find a place called '{query}'")
    place = pick_place(data["results"], name, country)
    label = f"{place['name']}, {place.get('country', '')}".strip(", ")
    return label, place["latitude"], place["longitude"]


def get_forecast(lat, lon):
    return get_json(FORECAST_URL, {
        "latitude": lat,
        "longitude": lon,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "timezone": "auto",
    })


def parse_forecast(data):
    """Pull the bits we need out of the API response into a list of days."""
    daily = data["daily"]
    days = []
    for i, day in enumerate(daily["time"]):
        days.append({
            "date": date.fromisoformat(day),
            "high": daily["temperature_2m_max"][i],
            "low": daily["temperature_2m_min"][i],
            "rain": daily["precipitation_probability_max"][i] or 0,
        })
    return days


def rain_verdict(chance):
    if chance >= 70:
        return "bring an umbrella"
    if chance >= 40:
        return "maybe"
    return "nope"


def print_table(city, days):
    print(f"\n7-day forecast for {city}\n")
    for d in days:
        print(f"  {d['date']:%a %d %b}   {d['low']:5.1f}° / {d['high']:5.1f}°   "
              f"rain {d['rain']:3.0f}%  ({rain_verdict(d['rain'])})")
    print()


def draw_chart(city, days, path=CHART_FILE):
    import matplotlib
    matplotlib.use("Agg")  # draw to a file, no window needed
    import matplotlib.pyplot as plt

    labels = [d["date"].strftime("%a\n%d") for d in days]
    x = range(len(days))

    fig, temp_ax = plt.subplots(figsize=(9, 4.5))
    rain_ax = temp_ax.twinx()  # second y-axis on the right for rain %

    rain_ax.bar(x, [d["rain"] for d in days], color="#3d5afe", alpha=0.18, label="chance of rain")
    rain_ax.set_ylim(0, 100)
    rain_ax.set_ylabel("chance of rain (%)")

    temp_ax.plot(x, [d["high"] for d in days], "o-", color="#ff5a1f", label="high")
    temp_ax.plot(x, [d["low"] for d in days], "o-", color="#141210", label="low")
    temp_ax.set_ylabel("temperature (°C)")
    temp_ax.set_xticks(list(x), labels)
    temp_ax.set_zorder(rain_ax.get_zorder() + 1)  # lines on top of bars
    temp_ax.patch.set_visible(False)
    temp_ax.set_title(f"Is it going to rain in {city}?", loc="left", fontweight="bold")
    temp_ax.legend(loc="upper left", frameon=False)

    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def main():
    name = " ".join(sys.argv[1:]) or "Como"
    try:
        city, lat, lon = find_city(name)
        days = parse_forecast(get_forecast(lat, lon))
    except ValueError as err:
        sys.exit(str(err))
    except OSError as err:
        sys.exit(f"Couldn't reach the weather service: {err}")

    print_table(city, days)
    print(f"Chart saved to {draw_chart(city, days)}")


if __name__ == "__main__":
    main()
