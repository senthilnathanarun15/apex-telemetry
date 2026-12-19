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
left_col , right_col = st.columns([3,1])

with left_col:
    if st.button("run lap"):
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

    lap_display_time = (f"{st.session_state.last_lap_time:.3f}s"
                        if st.session_state.last_lap_time is not None
                        else "--"
                        )

    st.session_state.lap_history.append(st.session_state.last_lap_time)

    st.metric("lap no : ", value=st.session_state.number_of_laps)
    st.metric("fuel left for laps", value=f"{st.session_state.fuel_laps} laps left")
    st.metric("lap_time", value=lap_display_time)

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
        st.rerun()
with right_col:

    alert = None
    if st.session_state.fuel_laps <= 0 :
        alert="tank empty , pit asap"

    elif st.session_state.fuel_laps < 5 or st.session_state.tyre_life < 45 :
        alert = "Low Fuel/tyre degredation , Driver PIT Soon !!"

    if alert and alert!= st.session_state.last_alert :
        st.session_state.pit_wall_chat.append(alert)
        st.session_state.last_alert = alert
    for msg in reversed(st.session_state.pit_wall_chat):
        if msg:
            st.write(msg)