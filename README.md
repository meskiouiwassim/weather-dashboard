# Is it going to rain

Gets a 7-day forecast for any city from the free [Open-Meteo](https://open-meteo.com) API (no API key needed), prints it, and plots it with Matplotlib.

![forecast chart](forecast.png)

## Run it

```bash
pip install -r requirements.txt
python weather.py            # Como by default
python weather.py "Paris, France"   # add a country if the name is ambiguous
python weather.py Milan
python weather.py "New York"
```

Example output:

```
7-day forecast for Como, Italy

  Sat 12 Dec     2.0° /   9.1°   rain  80%  (bring an umbrella)
  Sun 13 Dec     1.3° /   7.4°   rain  10%  (nope)
  ...
Chart saved to forecast.png
```

## Tests

The tests use a saved sample response, so they run without internet:

```bash
python -m unittest
```

## What I learned
- Calling a web API and reading its JSON response
- Two API calls in a row: city name → coordinates → forecast
- Handling errors like an unknown city or no internet
- Picking the right result when a name matches several places (searching "Como" first returns Comoros!)
- Plotting two kinds of data on one chart with two y-axes
