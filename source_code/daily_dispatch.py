from rain_lock import is_rain_locked

def dispatch_day(date, data, config):
    rows = []

    farms = data["farms"]
    n_demand = data["n_demand"]
    planting = data["planting"]
    nearest_stp = data["nearest_stp"]
    weather = data["weather"]

    agronomy = config["agronomic_constants"]
    logistics = config["logistics_constants"]
    env = config["environmental_thresholds"]

    n_per_ton = agronomy["nitrogen_content_kg_per_ton_biosolid"]
    truck_capacity = logistics["truck_capacity_tons"]

    rain_threshold = env["rain_lock_threshold_mm"]
    forecast_window = env["forecast_window_days"]

    if date not in n_demand.index:
        return rows

    today_n = n_demand.loc[date]

    candidates = []

    for _, farm in farms.iterrows():
        farm_id = farm["farm_id"]
        zone = farm["zone"]

        # 🌧️ Rain lock
        if is_rain_locked(weather, zone, date, rain_threshold, forecast_window):
            continue

        n_needed = today_n.get(farm_id, 0.0)
        if n_needed <= 0:
            continue

        # 🌱 Find active planting season
        plant_rows = planting[
            (planting["farm_id"] == farm_id) &
            (planting["plant_date"] <= date) &
            (planting["harvest_date"] >= date)
        ]

        if plant_rows.empty:
            urgency = 0.5  # default low urgency
        else:
            harvest_date = plant_rows.iloc[0]["harvest_date"]
            days_left = max((harvest_date - date).days, 1)
            urgency = 1 / days_left

        priority = n_needed * urgency
        candidates.append((priority, farm_id, n_needed))

    # 🔥 Serve high-priority farms first
    candidates.sort(reverse=True)

    for _, farm_id, n_needed in candidates:
        safe_n = n_needed * 0.97  # nitrogen safety buffer
        tons = min(truck_capacity, safe_n / n_per_ton)

        rows.append({
            "date": date.strftime("%Y-%m-%d"),
            "stp_id": nearest_stp[farm_id],
            "farm_id": farm_id,
            "tons_delivered": tons
        })

    return rows
