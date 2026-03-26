import requests
import pandas as pd
import streamlit as st
import plotly.express as px


@st.cache_data
def fetch_data(api_url):
    response = requests.get(api_url)
    return response.json()


owm_api_key = "NULL API KEY"

with open(".secrets/open_weather_app_api_key.txt") as omw_api_key_file:
    omw_api_key = omw_api_key_file.read()


st.header("Trip Data Planner")


lat1 = st.number_input("Start Latitude,  decimal (from  -90 to  90)",
    value= 28.148077255564807) or 28.148077255564807
lon1 = st.number_input("Start Longitude, decimal (from -180 to 180)",
    value= -81.84834377470216) or -81.84834377470216
lat2 = st.number_input("End Latitude,    decimal (from  -90 to  90)",
    value= 30.43504717384133) or 30.43504717384133
lon2 = st.number_input("End Longitude,   decimal (from -180 to 180)",
    value= -84.31783490345967) or -84.31783490345967

precision = st.slider("Precision", value=51, min_value=2, max_value=201) or 51

unit = st.selectbox("Unit",\
    ("standard", "metric", "imperial"))


if st.button("View Data"):
    raw_data = []

    for i in range(precision):
        interpolation = i / (precision - 1)
        lat = lat1 + interpolation + (lat2 - lat1)
        lon = lon1 + interpolation + (lon2 - lon1)

        url = "https://api.openweathermap.org/data/2.5/weather?"\
            f"lat={lat}&lon={lon}&format={format}&appid={omw_api_key}"
        data = fetch_data(url)
        raw_data.append((lat, lon, interpolation, data))

    print("Raw Data:")
    print(raw_data, sep="\n")

    interpolation_list = []
    cloud_coverage = []
    weather_descriptions = {}
    wind_info = {
        "Lat": [],
        "Lon": [],
        "% of Trip": [],
        "Speed": [],
        "Deg": [],
        "Gust": []
    }

    for (lat, lon, interpolation, data) in raw_data:
        interpolation_list.append(interpolation * 100)
        cloud_coverage.append(data["clouds"]["all"])

        weather_description = data["weather"][0]["description"]
        if weather_description in weather_descriptions:
            weather_descriptions[weather_description] += 1
        else:
            weather_descriptions[weather_description] = 1
        
        raw_wind_data = data["wind"]
        wind_info["Lat"].append(lat)
        wind_info["Lon"].append(lon)
        wind_info["% of Trip"].append(interpolation * 100)
        print(raw_wind_data)
        wind_info["Speed"].append(raw_wind_data.get("speed", None))
        wind_info["Deg"].append(raw_wind_data.get("deg", None))
        wind_info["Gust"].append(raw_wind_data.get("gust", None))
    
    print("\nCloud Coverage")
    print(cloud_coverage)

    print("\nWeather Descriptions")
    print(weather_descriptions)

    cloud_fig = px.line(
        pd.DataFrame({
            "Percent Distance of Trip": interpolation_list,
            "Percent Cloud Coverage": cloud_coverage
        }),
        x="Percent Distance of Trip",
        y="Percent Cloud Coverage"
    )
    st.plotly_chart(cloud_fig)

    weather_dataframe = pd.DataFrame({
        "Description": weather_descriptions.keys(),
        "Percent of Trip": [value * 100 / precision for value in
            weather_descriptions.values()]
    })
    weather_fig = px.pie(weather_dataframe, values="Percent of Trip",
        names="Description", title="Weather Along Trip")
    st.plotly_chart(weather_fig)

    st.write("Wind Info:")
    st.dataframe(pd.DataFrame(wind_info))
    

# Base URL in case I lose it:
# "https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API key}"