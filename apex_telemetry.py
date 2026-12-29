import random
import time
import pandas as pd
import streamlit as st
from numpy.ma.core import append
from streamlit import session_state

from car_config import tyre_compounds,car_modes,simulate_lap,track_selection,weather_types

st.set_page_config(page_title="apex_telemetry",layout="wide")

if "lap" not in st.session_state :
    st.session_state.lap = 1
    st.session_state.compound = "mediums"
    st.session_state.tyre_life = 100.0
    st.session_state.fuel_laps = 20.0
    st.session_state.mode = "balanced"
    st.session_state.lap_history = []
    st.session_state.number_of_laps = 0
    st.session_state.pit_stops = 0
    st.session_state.last_lap_time = None
    st.session_state.pit_wall_chat = []
    st.session_state.last_alert = None
    st.session_state.auto_raceing = False
    st.session_state.create_graph = False
    mode_select = car_modes[st.session_state.mode]
    track_points = [
        (200,140),
        (330,80),
        (200,30),
        (70,80),
    ]
    st.session_state.player_total_time = 0.0
    st.session_state.rival_total_time = 0.0
    st.session_state.rival_compound = "mediums"
    st.session_state.rival_tyre_life = 100.0
    st.session_state.race_finished = False
    st.session_state.total_laps = 30
    st.session_state.selected_track = "Silverstone"
    st.session_state.weather = "dry"
    st.session_state.rain_intensity = 0
    st.session_state.rival_pit_stops = 0
    st.session_state.rival_lap_history = []
    st.session_state.gap_history = []
    st.session_state.weather_history = []
    st.session_state.race_flag = "GREEN"
    st.session_state.flag_laps_left = 0
    st.session_state.drs_active = False
    st.session_state.drs_eligible = False
    st.session_state.drs_used_this_lap = False
    st.session_state.battery = 100

left_col , right_col = st.columns([3,1])
track = track_selection[st.session_state.selected_track]
base_lap_time = track["base_lap_time"]
with left_col:
    if st.session_state.race_finished :
        gap = st.session_state.player_total_time - st.session_state.rival_total_time
        winner = "p1 -- You Win" if gap <= 0 else "p2 -- Your Rival Wins"
        fastest_lap = min(st.session_state.lap_history) if st.session_state.lap_history else None
        avg_lap_time = (
            sum(st.session_state.lap_history) / len(st.session_state.lap_history) if st.session_state.lap_history
            else None
        )
        st.success(f"the checked flag is out , anddddd you were in  {winner} ")
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Final Gap ",f"{abs(gap):.2f}s {'ahead' if gap <= 0 else 'behind'}")
        c2.metric("No: of Pit Stops",st.session_state.pit_stops)
        c3.metric("Fastest Lap",f"{fastest_lap:.3f}s" if fastest_lap else "--")
        c4.metric("Average Lap",f"{avg_lap_time:.3f}s" if  avg_lap_time else "--" )

    else:

        def render_track_map(lap_number,compound,in_pits = False):
            dot_color = tyre_compound.get[compound,"#ffffff"]
            if in_pits:
                cx,cy = 200 , 162
                status_text = "In Pits"
            else:
                cx,cy = track_points[st.session_state.number_of_laps % len(track_points)]
                status_text = f"On Track , Lap no {st.session_state.number_of_laps}"

        def update_weather(lap_number):
            random_roll = random.random()
            if st.session_state.weather == "dry" and random_roll < 0.07:
                st.session_state.weather = "damp"
                st.session_state.pit_wall_chat.append(f"Lap {lap_number}: Light Rain starting , the track is Damp! Consider Inters")
            elif st.session_state.weather == "damp":
                if random_roll < 0.25 :
                    st.session_state.weather = "wet"
                    st.session_state.pit_wall_chat.append(f"Lap {lap_number} : Heavy Rain is coming ! the Track is Wet , recommend Wets to stay competitive")
                elif random_roll > 0.78:
                    st.session_state.weather = "dry"
                    st.session_state.pit_wall_chat.append(f"Lap {lap_number} : Rain is Clearing upp , the Track is Dry , slicks are the best here")
            elif st.session_state.weather == "wet" and random_roll < 0.22 :
                st.session_state.weather = "damp"
                st.session_state.pit_wall_chat.append(f"Lap {lap_number} : Rain is Easing , But Still There, its Damp , inters are best here")

        def simulate_rivals_lap(lap_number):
            weather = st.session_state.weather
            weather_data = weather_types[weather]
            ideal_tyre_type = weather_data["ideal_type"]

            ideal_compounds = {
                "dry":["softs","mediums","hards"],
                "damp":["inters"],
                "wet": ["wets"],
            }

            current_compound_type = tyre_compounds[st.session_state.rival_compound]["type"]
            wrong_tyre = current_compound_type != ideal_tyre_type

            should_pit = (
                 st.session_state.rival_tyre_life < random.randint(27, 35)
                 or (wrong_tyre and random.random() < 0.65 )
            )

            pit_time_loss = 0.0
            if should_pit:
                pit_time_loss = float(random.randint(*track["pit_time_loss"]))
                st.session_state.rival_tyre_life = 100.0
                st.session_state.rival_pit_stops += 1
                st.session_state.rival_compound = random.choice(ideal_compounds[weather])
                st.session_state.pit_wall_chat.append(
                    f"PIT WALL : the rival has boxed on lap {lap_number} for {st.session_state.rival_compound} due to the track being {weather}"
                                                      )

            base_pace = track["base_lap_time"] +  track["rival_pace_offset"]
            wear = tyre_compounds[st.session_state.rival_compound]["wear_per_lap"] * track["wear_multiplier"]
            st.session_state.rival_tyre_life = max(0.0,st.session_state.rival_tyre_life-wear)

            tyre_penality = (100.0 - st.session_state.rival_tyre_life) * 0.04
            wrong_tyre_rival = tyre_compounds[st.session_state.rival_compound]["type"]  != ideal_tyre_type
            weather_penalty = weather_data["wrong_tyre_penalty"] if wrong_tyre_rival else 0.0

            rival_lap_time = base_pace + tyre_penality + weather_penalty + pit_time_loss
            st.session_state.rival_total_time += rival_lap_time
            st.session_state.rival_lap_history.append(rival_lap_time)
            return rival_lap_time

        def update_race_flag(lap_number):

            if st.session_state.flag_laps_left > 0 :
                st.session_state.flag_laps_left -= 1
                if st.session_state.flag_laps_left == 0:
                    st.session_state.race_flag = "GREEN"
                    st.session_state.pit_wall_chat.append("The GREEN FLAG is outtt , the race contineues , push push ")
                return

            roll = random.random()
            if roll < 0.05:
                st.session_state.race_flag = "SC"
                st.session_state.flag_laps_left = random.randint(2,3)
                st.session_state.pit_wall_chat.append(f"on Lap: {lap_number} , the SAFTEY CAR has been Deployed , feld is bunching , if tyres or fuel are low , i suggest coming in now")
            if roll < 0.14 :
                st.session_state.race_flag = "VSC"
                st.session_state.flag_laps_left = random.randint(1,3)
                st.session_state.pit_wall_chat.append(f"on Lap: {lap_number} , the VIRTUAL SAFTEY CAR has been deployed , recommend to come in if your fuel or tyres are low")

        def pit_loss_with_flag(pit_time_loss):
            flag = st.session_state.race_flag
            if flag == "SC":
                return round(pit_time_loss * 0.5,1)
            if flag == "VSC":
                return round(pit_time_loss * 0.6 , 1)
            return float(pit_time_loss)

        def race_finish_check ():
            if st.session_state.number_of_laps >= st.session_state.total_laps :
                st.session_state.race_finished = True
                st.session_state.auto_raceing = False
                st.session_state.pit_wall_chat.append("checkered flag isss outt")

        gap_before_lap = st.session_state.player_total_time - st.session_state.rival_total_time
        drs_eligible = (
                    st.session_state.race_flag == "GREEN"
                    and st.session_state.weather != "wet"
                    and 0.0 < gap_before_lap <= 1.0
                )
        st.session_state.drs_eligible = drs_eligible
        can_press_drs = (
                    drs_eligible
                    and not st.session_state.drs_used_this_lap
                    and st.session_state.battery >= 15
                )

        if st.button("run lap"):
            update_weather(st.session_state.number_of_laps)
            update_race_flag(st.session_state.number_of_laps)
            mode_select = car_modes[st.session_state.mode]
            lap_time,new_tyre_life,new_fuel_laps = simulate_lap(
                base_lap_time,
                st.session_state.compound,
                st.session_state.mode,
                st.session_state.tyre_life,
                st.session_state.fuel_laps,
                track["wear_multiplier"],
                st.session_state.weather,
            )
            simulate_rivals_lap(st.session_state.number_of_laps)
            if st.session_state.drs_active:
                lap_time = round(max(base_lap_time*0.85,lap_time - 0.6),3)
                st.session_state.drs_active = False
            st.session_state.number_of_laps += 1
            st.session_state.last_lap_time = lap_time
            st.session_state.tyre_life = new_tyre_life
            st.session_state.fuel_laps = new_fuel_laps
            lap_time += mode_select["time_delta"]
            st.session_state.player_total_time += lap_time
            new_tyre_life *= mode_select["wear_multiplier"]
            new_fuel_laps *= mode_select["fuel_use"]
            st.session_state.lap_history.append(lap_time)
            st.session_state.gap_history.append(
                round(st.session_state.player_total_time - st.session_state.rival_total_time,3)
            )
            st.session_state.weather_history.append(st.session_state.weather)
            recharge = 12.0 if st.session_state.race_flag in ("VSC","SC") else 5.0
            if st.session_state.mode == "pushhhh" :
                recharge -= 2
            st.session_state.battery = min(100.0,max(0.0,st.session_state.battery + recharge))
            st.session_state.drs_used_this_lap = False
            race_finish_check()

        label = "pause race" if st.session_state.auto_raceing else "start race"
        if st.button(label):
            st.session_state.auto_raceing = not st.session_state.auto_raceing
            st.rerun()

        gap = st.session_state.player_total_time - st.session_state.rival_total_time
        if gap <= 0 :
            position = "P1"
            delta = f"{abs(gap):.2f}s ahead"
        else:
            position = "p2"
            delta = f"+{gap:.2f}s behind"

        lap_display_time = (f"{st.session_state.last_lap_time:.3f}s"
                            if st.session_state.last_lap_time is not None
                            else "--"
                            )

        weather_icons = {"dry":"🌅 Dry Track", "damp":"🌥️ Damp","wet":"🌦️ Rain " }

        st.metric("Track Condition", weather_icons[st.session_state.weather])
        st.metric("lap no : ", value=st.session_state.number_of_laps)
        st.metric("fuel left for laps", value=f"{st.session_state.fuel_laps} laps left")
        st.metric("lap_time", value=lap_display_time)
        st.metric("position and delta",position,delta)

        tyre_pct = max(0.0,min(1.0,st.session_state.tyre_life/ 100.0))
        fuel_pct = max(0.0,min(1.0,st.session_state.fuel_laps/20.0))

        st.progress(tyre_pct,text=f"Tyre life {st.session_state.tyre_life:.1f}% ({st.session_state.compound})")
        st.progress(fuel_pct,text=f"fuel left {st.session_state.fuel_laps} / 20")

        if st.button("activate drs" , disabled= not can_press_drs):
            st.session_state.drs_active = True
            st.session_state.drs_used_this_lap = True
            st.session_state.battery = max(0.0,st.session_state.battery - 15)
            st.session_state.pit_wall_chat.append(F"DRS has been Deployed , Battery is At {st.session_state.battery}%")
            st.rerun()

        st.subheader("battery percentage")
        st.metric("ERS battery" ,f" {st.session_state.battery:.0f}%")
        st.progress(st.session_state.battery / 100)
        next_compound = st.segmented_control(
            "next tire compound",
            options=list(tyre_compounds.keys()),
            default=st.session_state.compound,
            width="stretch",
        )

        car_mode = st.segmented_control("select engine mode ",
                                        options=list(car_modes.keys()),
                                        default=st.session_state.mode,
                                        width="stretch",
                                        )

        if st.button("pit stop"):
            with st.spinner("Boxing... changing tyres and refueling"):
                time.sleep(1.5)
                pit_time_loss = random.randint(*track["pit_time_loss"])
                st.session_state.compound = next_compound
                st.session_state.tyre_life = 100.0
                st.session_state.fuel_laps = 20.0
                st.session_state.pit_stops += 1
                st.session_state.player_total_time += pit_time_loss
                if st.session_state.last_lap_time is not None:
                    st.session_state.last_lap_time += pit_time_loss
                st.session_state.pit_wall_chat.append(
                    f"Lap {st.session_state.number_of_laps}: Boxed for {next_compound} (+{pit_time_loss}s)."
                )
            st.rerun()

    if st.button("restart race"):
        st.session_state.lap = 1
        st.session_state.compound = "mediums"
        st.session_state.tyre_life = 100.0
        st.session_state.fuel_laps = 20.0
        st.session_state.mode = "balanced"
        st.session_state.lap_history = []
        st.session_state.number_of_laps = 0
        st.session_state.pit_stops = 0
        st.session_state.last_lap_time = None
        st.session_state.pit_wall_chat = []
        st.session_state.last_alert = None
        st.session_state.auto_raceing = False
        st.session_state.create_graph = False
        mode_select = car_modes[st.session_state.mode]
        track_points = [
                (200, 140),
                (330, 80),
                (200, 30),
                (70, 80),
            ]
        st.session_state.player_total_time = 0.0
        st.session_state.rival_total_time = 0.0
        st.session_state.rival_compound = "mediums"
        st.session_state.rival_tyre_life = 100.0
        st.session_state.race_finished = False
        st.session_state.total_laps = 30
        st.session_state.selected_track = "Silverstone"
        st.session_state.weather = "dry"
        st.session_state.rain_intensity = 0
        st.rerun()

    if st.session_state.create_graph and st.session_state.lap_history:
        pace_laps = list(range(1,len(st.session_state.lap_history)+1))

        pace_of_cars_df = pd.DataFrame(
        {
            "Lap": pace_laps,
            "you (s) ": st.session_state.lap_history,
            "Rival (s)": st.session_state.rival_lap_history[:len(pace_laps)],
        }
        ).set_index("Lap")

        st.subheader("Lap Time Comparison")
        st.line_chart(pace_of_cars_df)
        if st.session_state.gap_history:
            gap_laps = list(range(1,len(st.session_state.gap_history)+1))
            gap_chart_df = pd.DataFrame(
                {
                    "Lap" : gap_laps,
                    "Gap (You - Rival)" : st.session_state.gap_history[:len(gap_laps)]
                }
            ).set_index("Lap")
            st.subheader("Gap Between You and Your Rival")
            st.line_chart(gap_chart_df)

with right_col:

    alert = None
    if st.session_state.fuel_laps <= 0 :
        alert="tank empty , pit asap"

    elif st.session_state.fuel_laps < 5 or st.session_state.tyre_life < 45 :
        alert = "Low Fuel/tyre degredation , Driver PIT Soon !!"

    if 0 < gap < 3.0 :
        gap_alert = "your within 3 seconds of your rival , push push "
        if st.session_state.last_alert != gap_alert :
            st.session_state.pit_wall_chat.append(gap_alert)
            st.session_state.last_alert = gap_alert

    if alert and alert!= st.session_state.last_alert :
        st.session_state.pit_wall_chat.append(alert)
        st.session_state.last_alert = alert

    for msg in reversed(st.session_state.pit_wall_chat[-6:]):
        if msg:
            st.warning(msg)

    st.session_state.create_graph = st.checkbox(label="create race graph ")

    total_laps_input = st.number_input(
                        "race distance(in laps)",
                        min_value= 5 ,
                        max_value= 80,
                        value=st.session_state.total_laps,
                        step=5,
                        key = "total_laps_input",
                        disabled=st.session_state.number_of_laps > 0 or st.session_state.get("race_finished",False)

                                       )
    st.session_state.total_laps = int(total_laps_input)

    track_choice = st.selectbox("cicuit",
                                options=list(track_selection.keys()),
                                index = list(track_selection.keys()).index(st.session_state.selected_track),
                                disabled=(
                                    st.session_state.number_of_laps > 0
                                    or st.session_state.get("race_finished",False)
                                        ),
                                )
    st.session_state.selected_track = track_choice
    track = track_selection[st.session_state.selected_track]
    st.caption(
        f"{track['discription_for_users']} , base_time :{track['base_lap_time']}s , Wear: {track['wear_multiplier']}x "
    )

    st.caption(f"Rival is on {st.session_state.rival_compound}" 
        f"Their tyre life : {st.session_state.rival_tyre_life:.2f}"
        f"pitstops : {st.session_state.rival_pit_stops}"
    )

if st.session_state.auto_raceing:
    time.sleep(1.5)
    update_weather(st.session_state.number_of_laps)
    update_race_flag(st.session_state.number_of_laps)
    mode_select = car_modes[st.session_state.mode]
    lap_time,new_tyre_life,new_fuel_laps = simulate_lap(
            base_lap_time,
            st.session_state.compound,
            st.session_state.mode,
            st.session_state.tyre_life,
            st.session_state.fuel_laps,
            track["wear_multiplier"],
            st.session_state.weather,
        )
    simulate_rivals_lap(st.session_state.number_of_laps)
    if st.session_state.drs_active:
        lap_time = round(max(base_lap_time*0.85,lap_time - 0.6),3)
        st.session_state.drs_active = False
    st.session_state.number_of_laps += 1
    st.session_state.last_lap_time = lap_time
    st.session_state.tyre_life = new_tyre_life
    st.session_state.fuel_laps = new_fuel_laps
#    lap_time += mode_select["time_delta"]
    st.session_state.player_total_time += lap_time
#    new_tyre_life *= mode_select["wear_multiplier"]
#    new_fuel_laps *= mode_select["fuel_use"]
    st.session_state.lap_history.append(lap_time)
    st.session_state.gap_history.append(
        round(st.session_state.player_total_time - st.session_state.rival_total_time,3)
        )
    st.session_state.weather_history.append(st.session_state.weather)
    recharge = 12.0 if st.session_state.race_flag in ("VSC","SC") else 5.0
    if st.session_state.mode == "pushhhh" :
        recharge -= 2
    st.session_state.battery = min(100.0,max(0.0,st.session_state.battery + recharge))
    st.session_state.drs_used_this_lap = False

    if st.session_state.auto_raceing and not st.session_state.race_finished :
        race_finish_check()
        st.rerun()