def carbon_gain(n_kg, biosolid_kg, config):
    agronomy = config["agronomic_constants"]
    return (
        n_kg * agronomy["synthetic_n_offset_credit_kg_co2_per_kg_n"] +
        biosolid_kg * agronomy["soil_organic_carbon_gain_kg_co2_per_kg_biosolid"]
    )

def transport_cost(distance_km, config):
    logistics = config["logistics_constants"]
    return distance_km * logistics["diesel_emission_factor_kg_co2_per_km"]
