import time
from cProfile import label

import streamlit as st
from streamlit import session_state

from car_config import tyre_compounds,car_modes,simulate_lap

st.set_page_config(page_title="apex_telemetry",layout="wide")
base_lap_time = 90.0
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
left_col , right_col = st.columns([3,1])

with left_col:

    def render_track_map(lap_number,compound,in_pits = False):
        dot_color = tyre_compound.get[compound,"#ffffff"]

    if st.button("run lap"):
        mode_select = car_modes[st.session_state.mode]
        lap_time,new_tyre_life,new_fuel_laps = simulate_lap(
            base_lap_time,
            st.session_state.compound,
            st.session_state.mode,
            st.session_state.tyre_life,
            st.session_state.fuel_laps
        )
        st.session_state.number_of_laps += 1
        st.session_state.last_lap_time = lap_time
        st.session_state.tyre_life = new_tyre_life
        st.session_state.fuel_laps = new_fuel_laps
        lap_time += mode_select["time_delta"]
        new_tyre_life *= mode_select["wear_multiplier"]
        new_fuel_laps *= mode_select["fuel_use"]
        st.session_state.lap_history.append(lap_time)

    label = "pause race" if st.session_state.auto_raceing else "start race"
    if st.button(label):
        st.session_state.auto_raceing = not st.session_state.auto_raceing
        st.rerun()

    lap_display_time = (f"{st.session_state.last_lap_time:.3f}s"
                        if st.session_state.last_lap_time is not None
                        else "--"
                        )


    st.metric("lap no : ", value=st.session_state.number_of_laps)
    st.metric("fuel left for laps", value=f"{st.session_state.fuel_laps} laps left")
    st.metric("lap_time", value=lap_display_time)

    tyre_pct = max(0.0,min(1.0,st.session_state.tyre_life/ 100.0))
    fuel_pct = max(0.0,min(1.0,st.session_state.fuel_laps/20.0))

    st.progress(tyre_pct,text=f"Tyre life {st.session_state.tyre_life:.1f}% ({st.session_state.compound})")
    st.progress(fuel_pct,text=f"fuel left {st.session_state.fuel_laps} / 20")

    next_compound = st.segmented_control(
        "next tire compound",
        options=list(tyre_compounds.keys()),
        default=st.session_state.compound,
        width= "stretch",
    )

    car_mode = st.segmented_control("select engine mode ",
                                    options= list(car_modes.keys()),
                                    default=st.session_state.mode,
                                    width="stretch",
                                    )

    if st.button("pit stop"):
        st.session_state.pit_wall_chat.append(" Driver: i have entered the pits ")
        with st.spinner("changing tires and fueling the car"):
            time.sleep(2.5)
        st.session_state.compound = next_compound
        st.session_state.fuel_laps = 20.0
        st.session_state.tyre_life = 100.0
        st.session_state.pit_stops += 1
        st.session_state.pit_wall_chat.append(f"box box , fited {next_compound}")
        st.session_state.last_alert = None

    if st.button("restart race"):
        st.session_state.lap = 1
        st.session_state.compound = "mediums"
        st.session_state.tyre_life = 100.0
        st.session_state.fuel_laps = 20.0
        st.session_state.mode = "balanced"
        st.session_state.lap_history = []
        st.session_state.number_of_laps = 0
        st.session_state.last_lap_time=None
        st.session_state.pit_stops = 0
        st.session_state.pit_wall_chat = []
        st.session_state.last_alert = None
        st.rerun()
    if st.session_state.create_graph :
        st.subheader("lap time graph")
        st.line_chart(st.session_state.lap_history,
                      x_label="No: of Laps",
                      y_label="Lap Time (s)"
                      )

with right_col:

    alert = None
    if st.session_state.fuel_laps <= 0 :
        alert="tank empty , pit asap"

    elif st.session_state.fuel_laps < 5 or st.session_state.tyre_life < 45 :
        alert = "Low Fuel/tyre degredation , Driver PIT Soon !!"

        if car_mode and car_mode != st.session_state.mode:
            st.session_state.mode = car_mode

    if alert and alert!= st.session_state.last_alert :
        st.session_state.pit_wall_chat.append(alert)
        st.session_state.last_alert = alert
    for msg in reversed(st.session_state.pit_wall_chat[-6:]):
        if msg:
            st.warning(msg)
    st.session_state.create_graph = st.checkbox(label="create race graph ")
if st.session_state.auto_raceing:
    mode_select = car_modes[st.session_state.mode]
    time.sleep(1.5)
    lap_time, new_tyre_life, new_fuel_laps = simulate_lap(
        base_lap_time,
        st.session_state.compound,
        st.session_state.mode,
        st.session_state.tyre_life,
        st.session_state.fuel_laps
    )
    st.session_state.number_of_laps += 1
    st.session_state.last_lap_time = lap_time
    st.session_state.tyre_life = new_tyre_life
    st.session_state.fuel_laps = new_fuel_laps
    lap_time += mode_select["time_delta"]
    new_tyre_life *= mode_select["wear_multiplier"]
    new_fuel_laps *= mode_select["fuel_use"]
    st.session_state.lap_history.append(lap_time)
    st.rerun()
