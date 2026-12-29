tyre_compounds = {
    "softs" : {
        "time_diff": -0.8,
        "wear_per_lap": 10,
        "color":"#ff3b30",
        "type" : "dry",
        },
    "mediums" : {
        "time_diff": 0.0,
        "wear_per_lap": 6,
        "color":"#ffcc00",
        "type" : "dry",
    },
    "hards" : {
        "time_diff":0.6,
        "wear_per_lap":4,
        "color":"#ffffff",
        "type" : "dry",
    },
    "inters" : {
        "time_diff" : 1.5,
        "wear_per_lap":4.0,
        "type" : "damp",
    },
    "wets" : {
        "time_diff" : 3.2,
        "wear_per_lap":3.0,
        "type" : "wet",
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

track_selection = {
    "monza": {
        "base_lap_time":80.5,
        "pit_time_loss":(21,25),
        "wear_multiplier": 0.85,
        "rival_pace_offset":0.15,
        "discription_for_users": "easy to manage the tyres , overall Easy"
    },
    "Silverstone": {
        "base_lap_time": 88.5,
        "pit_time_loss":(19,23),
        "wear_multiplier": 1.15,
        "rival_pace_offset":0.0,
        "discription_for_users": "the tyre load is noticeably higher , also watch out , rivals are out to get you , overall medium",
    },
    "Singapore": {
        "base_lap_time": 96.0,
        "pit_time_loss":(24,28),
        "wear_multiplier": 1.3,
        "rival_pace_offset":-0.10,
        "discription_for_users": "the circuit is brutal , with the most tyre load , you car is the worst here , the rivals have a clear advantage"
    }
}

weather_types = {
    "dry":{
        "rain_chance": 0.08,
        "ideal_type" : "dry",
        "wrong_tyre_penalty" : 4.5,
    },
    "damp":{
        "rain_chance" : 0.30,
        "ideal_type" : "damp",
        "wrong_tyre_penalty" : 6.0,
    },
    "wet":{
        "rain_chance":1.25,
        "ideal_type" : "wet",
        "wrong_tyre_penalty" : 9.5,
    }
}

def simulate_lap(base_lap_time,compound,mode,tyre_life,fuel_laps,track_wear_multiplier,weather = "dry"):
    comp_data = tyre_compounds[compound]
    mode_data = car_modes[mode]
    weather_data = weather_types[weather]

    weather_penalty = 0.0
    if comp_data["type"] != weather_data["ideal_type"]:
        weather_penalty = weather_data["wrong_tyre_penalty"]
    used_pct = 100.0 - tyre_life
    time_penalty = used_pct * 0.025
    if tyre_life < 40.0:
        time_penalty+=(40-tyre_life)*0.09
    fuel_penalty = fuel_laps*0.03
    lap_time =(base_lap_time
              +comp_data["time_diff"]
              +time_penalty
              +fuel_penalty
              +mode_data["time_delta"]
              +weather_penalty)
    wear_this_lap = comp_data["wear_per_lap"] * mode_data["wear_multiplier"] * track_wear_multiplier
    new_tyre_life = max(0.0,tyre_life - wear_this_lap)
    new_fuel_laps = max(0.0,fuel_laps - mode_data["fuel_use"] )
    return round(lap_time,3), round(new_tyre_life,1),round(new_fuel_laps,2)