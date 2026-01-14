import pandas as pd

def is_rain_locked(weather_df, zone, date, threshold_mm, window_days):
    start = pd.to_datetime(date)
    end = start + pd.Timedelta(days=window_days - 1)

    window_df = weather_df[
        (weather_df["date"] >= start) &
        (weather_df["date"] <= end)
    ]

    total_rain = window_df[zone].sum()
    return total_rain > threshold_mm
