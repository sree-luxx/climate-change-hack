import pandas as pd
import json
from distance_utils import haversine_km


def compute_nearest_stp(farms_df, stps_df):
    """
    Precompute nearest STP for each farm (static geography → compute once)
    Returns: dict { farm_id: stp_id }
    """
    nearest = {}

    for _, farm in farms_df.iterrows():
        min_dist = float("inf")
        nearest_stp_id = None

        for _, stp in stps_df.iterrows():
            dist = haversine_km(
                farm["lat"], farm["lon"],
                stp["lat"], stp["lon"]
            )
            if dist < min_dist:
                min_dist = dist
                nearest_stp_id = stp["stp_id"]

        nearest[farm["farm_id"]] = nearest_stp_id

    return nearest


def load_all_data():
    # ---------- Config ----------
    with open("data/config.json") as f:
        config = json.load(f)

    # ---------- Core CSVs ----------
    farms = pd.read_csv("data/farm_locations.csv")
    stps = pd.read_csv("data/stp_registry.csv")

    weather = pd.read_csv(
        "data/daily_weather_2025.csv",
        parse_dates=["date"]
    )

    n_demand = pd.read_csv(
        "data/daily_n_demand.csv",
        parse_dates=["date"]
    ).set_index("date")

    planting = pd.read_csv(
        "data/planting_schedule_2025.csv",
        parse_dates=["plant_date", "harvest_date"]
    )

    # ---------- Performance Optimization ----------
    nearest_stp = compute_nearest_stp(farms, stps)

    return {
        "config": config,
        "farms": farms,
        "stps": stps,
        "weather": weather,
        "n_demand": n_demand,
        "planting": planting,
        "nearest_stp": nearest_stp
    }
