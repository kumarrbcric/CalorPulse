import numpy as np
import pandas as pd
from data_loader import fetch_live,locate


def calculate_wbgt(df:pd.DataFrame) -> pd.DataFrame:
    temp=df["temp_c"]
    rh=df["rh_percent"]
    wind=df["wind_kmh"]
    solar=df["solar_wm2"]
    # Vapor pressure (hPa)
    e=(rh/100)*6.105*np.exp((17.27*temp)/(237.7+temp))

    #Outdoor WBGT Formula
    wbgt=((0.567*temp)+(0.393*e)+3.94+(0.002*solar)-(0.04*wind))
    df["wbgt_c"]=np.round(wbgt,2)
    return df



def calculate_utci(df:pd.DataFrame) -> pd.DataFrame:
    temp=df["temp_c"]
    rh=df["rh_percent"]
    wind=df["wind_kmh"]
    solar=df["solar_wm2"]
    #wind speed conversion(km/hr to m/s)
    wind_m_s=wind/3.6
    #UTCI Approximation formula
    utci=(temp+(0.33*(rh/10))-(0.70*wind_m_s)+(0.005*solar)-4.00)
    df["utci_c"]=np.round(utci,2)
    return df


def categorize_heat_risk(wbgt_val:float) -> str:
    if wbgt_val<26.7:
        return "LOW(Safe)"
    elif 26.7<=wbgt_val<29.4:
        return "MODERATE(Caution)"
    elif 29.4<=wbgt_val<31.0:
        return "HIGH(Warning)"
    else:
        return "EXTREME DANGER(Red Alert)"

if __name__ == "__main__":
    lat,lon=locate()
    if lat is not None  and lon is not None:
        weather_df=fetch_live(lat,lon)
        if  weather_df is not None:
            weather_df=calculate_wbgt(weather_df)
            weather_df=calculate_utci(weather_df)
            weather_df["risk_level"]=weather_df["wbgt_c"].apply(categorize_heat_risk)
            print("\n--- BIOMETEOROGICAL STRESS ENGINE RESULTS ---")
            print(weather_df[["timestamp","temp_c","solar_wm2","wbgt_c","utci_c","risk_level",]].iloc[10:15])
    
