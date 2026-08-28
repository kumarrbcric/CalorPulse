import pandas  as pd
import requests
from datetime import datetime


def fetch_live(lat:float,lon:float):
    print(f"--Fetching Weather for lat: {lat},Lon: {lon} at"
          f"{datetime.now().strftime('%Y-%m-%d %H::%M')}---")
    url="https://api.open-meteo.com/v1/forecast"
    params={
        "latitude":lat,
        "longitude":lon,
        "hourly":["temperature_2m","relative_humidity_2m","wind_speed_10m","direct_radiation"],
        "forecast_days": 1,
        "timezone":"auto"
        }
    try:
        response=requests.get(url,params,timeout=10)
        response.raise_for_status()
        hourly_data=response.json()["hourly"]
        df=pd.DataFrame(hourly_data)
        df=df.rename(columns={
            "time": "timestamp",
            "temperature_2m": "temp_c",
            "relative_humidity_2m":"rh_percent",
            "wind_speed_10m":"wind_kmh",
            "direct_radiation":"solar_wm2"
                })
        print("SUCCESS:Real time weather data recieved")
        return df
    except Exception as e:
        print(f"Error fetching live weather: {e}")
        return None
def locate():
    """Detects real_time  location.Returns if network fails"""
    try:
        res=requests.get('http://ip-api.com/json/', timeout=5)
        data=res.json()
        print(f"Auto-Detected Location: {data.get('city')},{data.get('regionName')}")
        return data.get('lat'),data.get('lon')
    except Exception as e:
        print(f"Location detection Failed:{e}")
        return None,None
if __name__=="__main__":
    #Fetch real-time device location
    user_lat,user_lon= locate()
    if user_lat is not None and user_lon is not None:
        live_df=fetch_live(lat=user_lat,lon=user_lon)
        if live_df is not None:
            print("\nYour Current Location's Live Hourly Data:")
            print(live_df.head())
    else:
        print(
            "Could not retrieve dynamic coordinates.Please check your internet"
            "connection"
            )








