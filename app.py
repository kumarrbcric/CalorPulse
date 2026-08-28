from datetime import datetime
import pandas as pd
from advisory_engine import process_full_heat_advisory
import requests
import streamlit as st
from stress_engine import fetch_live,locate

#1.Mobile-Friendly Page Setup
st.set_page_config(page_title="CalorPulse-Heat Stress Alert",layout="centered")

#2.Mobile Push Alert Function (ntfy.sh)
def send_free_push(title,message):
    try:
        url="https://ntfy.sh/calorpulse_hackathon_alert_2026"
        requests.post(url,data=message.encode("utf-8"),headers={"Title":title,"Priority":"high"},)
        st.toast("Push Notification Sent to Mobile!")
    except Exception as e:
        st.error(f"Alert failed:{e}")

#3.App Title Header
st.title("CalorPulse")
st.caption("Biometeorological Heat Stress & Labor Safety Monitoring System")
#4.Fetch Live Location & Weather Data
with st.spinner("Detecting Location & Fetching  Live Weather Data..."):
    lat,lon=locate()

    if lat and lon:
        raw_df=fetch_live(lat,lon)

        if raw_df is not None:
            final_df=process_full_heat_advisory(raw_df)
            current_hour=datetime.now().hour
            now_data=final_df.iloc[current_hour]
            #5. Current Live Alert Metrics
            st.markdown("###Current Live Metrics")
            col1,col2=st.columns(2)
            col1.metric(label="Temperature",value=f"{now_data['temp_c']}C")
            col2.metric(label="WBGT Index",value=f"{now_data['wbgt_c']}C")

            #Dynamic Risk Alert Banner
            risk=now_data["risk_level"]
            if "EXTREME " in risk  or "Red" in risk:
                st.error(f"**Risk Level:**{risk}")
            elif "High" in risk  or "Orange" in risk:
                st.warning(f"**Risk Level :**{risk}")
            else:
                st.success(f"**Risk Level:**{risk}")

                
            #6.Safety Advisories & Guidelines
            st.markdown("### Safety Advisories")
            st.info(f"**Hydration:** {now_data['hydration_req']}")
            st.info(f"**Work-Rest Cycle:** {now_data['work_rest_cycle']}")
            st.write(f"**Action Required:**{now_data['safety_action']}")


            #7.AUTOMATED Push Alert (Triggers Automatically on High /Extreme Risk)
            if "last_alert_sent" not in st.session_state:
                st.session_state.last_alert_sent=None

            if ("EXTREME" in risk or "High" in risk or "Red" in risk or "Orange" in risk) and st.session_state.last_alert_sent != current_hour:
                alert_text =(f"AUTOMATED ALERT! WBGT: {now_data['wbgt_c']}C | Risk Level:"f" {risk}\nAction: {now_data['safety_action']}")
                send_free_push("CalorPulse Heat Alert",alert_text)
                st.session_state.last_alert_sent=current_hour

            
           


            #8.Next 4 Hours Forecast Table
            st.markdown("### Next 4 Hours Forecast")
            next_limit=min(current_hour+5,len(final_df))
            forecast_df=final_df.iloc[current_hour+1: next_limit]

            st.dataframe(forecast_df[["timestamp","temp_c","wbgt_c","risk_level","hydration_req","work_rest_cycle",]],use_container_width=True,)
            

            
                
                            
            
