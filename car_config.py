tyre_compounds = {
    "softs" : {
        "time_diff": -0.8,
        "wear_per_lap": 10,
        "color":"#ff3b30",
        },
    "mediums" : {
        "time_diff": 0.0,
        "wear_per_lap": 6,
        "color":"#ffcc00",
    },
    "Hards" : {
        "time_diff":0.6,
        "wear_per_lap":4,
        "color":"#ffffff",
    },
}
car_modes = {
    "Conserve":{
        "time_delta":0.6,
        "wear_multiplier":0.8,
        "fuel_use":0.8,
        },
    "balanced": {
        "time_delta": 0.0,
        "wear_multiplier":1.0,
        "fuel_use":1.0,
        },
    "pushhhh":{
        "time_delta":-0.7,
        "wear_multiplier":1.5,
        "fuel_use":1.25,
        }
    }
def simulate_lap(base_lap_time,compound,mode,tyre_life,fuel_laps,):
    comp_data = tyre_compounds[compound]
    mode_data = car_modes[mode]

    used_pct = 100.0 - tyre_life
    time_penalty = used_pct * 0.025
    if tyre_life < 40.0:
        time_penalty+=(40-tyre_life)*0.09
    fuel_penalty = fuel_laps*0.03
    lap_time =(base_lap_time
              +comp_data["time_diff"]
              +time_penalty
              +fuel_penalty
              +mode_data["time_delta"])
    new_tyre_life = max(0.0,tyre_life - (comp_data["wear_per_lap"] * mode_data["wear_multiplier"]))
    new_fuel_laps = max(0.0,fuel_laps - mode_data["fuel_use"] )
    return round(lap_time,3), round(new_tyre_life,1),round(new_fuel_laps,2)