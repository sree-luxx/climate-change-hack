from rain_lock import is_rain_locked

def dispatch_day(date, data, config):
    rows = []

    farms = data["farms"]
    n_demand = data["n_demand"]
    nearest_stp = data["nearest_stp"]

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

    for _, farm in farms.iterrows():
        farm_id = farm["farm_id"]
        zone = farm["zone"]

        if is_rain_locked(data["weather"], zone, date, rain_threshold, forecast_window):
            continue

        n_needed = today_n.get(farm_id, 0.0)
        if n_needed <= 0:
            continue

        tons = min(truck_capacity, n_needed / n_per_ton)

        rows.append({
            "date": date.strftime("%Y-%m-%d"),
            "stp_id": nearest_stp[farm_id],
            "farm_id": farm_id,
            "tons_delivered": tons
        })

    return rows
