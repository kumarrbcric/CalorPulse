from datetime import datetime
import pandas as pd
from stress_engine import( calculate_utci,calculate_wbgt,categorize_heat_risk,fetch_live,locate,)


def generate_advisory(wbgt: float)-> dict:
    """Generate precise health and labor safet advisories based on WBGT."""
    if wbgt<26.7:
        return {"hydration":"250 ml/hour","work_rest_cycle":"Continuous work(Normal)","action":"Safe condition.Maintain normal activities.",}
    elif 26.7<=wbgt<29.4:
        return {"hydration":"500 ml/hour","work_rest_cycle":"45 mins work/15 mins shade rest","action":"Caution.Ensure shade availablity and regular water breaks.",}
    elif 29.4<=wbgt<31.0:
        return {"hydration":"750 ml+Electrolytes/hour","work_rest_cycle":"30 mins work/30 mins shade rest","action":"High Risk.Suspend heavy manual outdoor activities during midday.",}
    else:
        return {"hydration":"1 litre +Electrolytes/hour","work_rest_cycle":"15 mins work/45 mins shade rest","action":("Extreme Danger.Stop all non_essential outdoor labor." "Heat stroke risk!"),}


def process_full_heat_advisory(df:pd.DataFrame)->pd.DataFrame:
    """Combines WBGT calculations with health advisories."""
    df=calculate_wbgt(df)
    df=calculate_utci(df)
    df["risk_level"]=df["wbgt_c"].apply(categorize_heat_risk)

    #Attach advisory components
    advisories=df["wbgt_c"].apply(generate_advisory)
    df["hydration_req"]=advisories.apply(lambda x: x["hydration"])
    df["work_rest_cycle"]=advisories.apply(lambda x: x["work_rest_cycle"])
    df["safety_action"]=advisories.apply(lambda x: x["action"])

    return df


if __name__ == "__main__":
    lat,lon=locate()

    if lat and lon:
        raw_df=fetch_live(lat,lon)
        if raw_df is not None:
            final_df=process_full_heat_advisory(raw_df)
            current_hour=datetime.now().hour
            now_data=final_df.iloc[current_hour]
            time_display=str(now_data["timestamp"]).split("T")[-1][:5]
            print("\n================================")
            print(f"CURRENT HOUR LIVE ALERT ({time_display})")
            print("==================================")
            print(f"Temp/WBGT:{now_data['temp_c']}C/{now_data['wbgt_c']}C")
            print(f"Risk Level   :  {now_data['risk_level']}")
            print(f"Hydration   :  {now_data['hydration_req']}")
            print(f"Work-Rest   :  {now_data['work_rest_cycle']}")
            print(f"Action   :  {now_data['safety_action']}")
            print("===================================\n")
            next_hours_limit=min(current_hour+5,len(final_df))
            

            print("FORECAST FOR NEXT 4 HOURS:")
            print( final_df[["timestamp","temp_c","wbgt_c","risk_level","hydration_req","work_rest_cycle","safety_action",]].iloc[current_hour+1:next_hours_limit])
            
