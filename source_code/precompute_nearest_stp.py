from distance_utils import haversine_km

def compute_nearest_stp(farms, stps):
    nearest = {}

    for _, farm in farms.iterrows():
        min_dist = float("inf")
        nearest_stp_id = None

        for _, stp in stps.iterrows():
            dist = haversine_km(
                stp["lat"], stp["lon"],
                farm["lat"], farm["lon"]
            )
            if dist < min_dist:
                min_dist = dist
                nearest_stp_id = stp["stp_id"]

        nearest[farm["farm_id"]] = nearest_stp_id

    return nearest
