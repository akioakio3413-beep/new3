import requests
from geopy.geocoders import Nominatim
import datetime
import os

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

def get_weather(city_name: str):
    # 地域名を自動で英語に変換
    geolocator = Nominatim(user_agent="weather_bot")
    location = geolocator.geocode(city_name)
    if not location:
        return f"{city_name} の位置情報が見つかりませんでした。"

    lat, lon = location.latitude, location.longitude

    # OpenWeather One Call API v2.5
    url = "https://api.openweathermap.org/data/2.5/onecall"
    params = {
        "lat": lat,
        "lon": lon,
        "exclude": "minutely,alerts",
        "units": "metric",
        "appid": OPENWEATHER_API_KEY
    }

    res = requests.get(url, params=params)
    if res.status_code != 200:
        return f"天気情報の取得に失敗しました。ステータスコード: {res.status_code}"

    data = res.json()

    # 今日・明日の天気
    weather_msg = f"{city_name} の天気情報:\n"
    for i, day in enumerate(data["daily"][:2]):
        date_str = "今日" if i == 0 else "明日"
        temp_max = day["temp"]["max"]
        temp_min = day["temp"]["min"]
        weather_msg += f"{date_str}の最高気温: {temp_max}°C, 最低気温: {temp_min}°C\n"

    # 3時間ごとの降水確率（今日と明日の 0-21時）
    weather_msg += "\n3時間ごとの降水確率:\n"
    hourly = data.get("hourly", [])
    now = datetime.datetime.now()
    for h in range(0, 24*2, 3):  # 今日と明日
        if h < len(hourly):
            hour_dt = datetime.datetime.fromtimestamp(hourly[h]["dt"])
            pop = hourly[h].get("pop", 0) * 100
            weather_msg += f"{hour_dt.month}/{hour_dt.day} {hour_dt.hour}時: {pop:.0f}%\n"

    return weather_msg
