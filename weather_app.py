import requests
from datetime import datetime
from tkinter import *
from tkinter import ttk
import os
import sys


LATITUDE = 25.0478
LONGITUDE = 121.5318
LOCATION_NAME = "Taipei"

TK_WIDTH = 500
TK_HEIGHT = 650

tk = Tk()
tk.title("Weather Forecast")
tk.resizable(False, False)

screen_width = tk.winfo_screenwidth()
screen_height = tk.winfo_screenheight()
x = int((screen_width / 2) - (TK_WIDTH / 2))
y = int((screen_height / 2) - (TK_HEIGHT / 2))
tk.geometry(f"{TK_WIDTH}x{TK_HEIGHT}+{x}+{y}")


def resource_path(relative_path):
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)


main_frame = Frame(tk)
main_frame.pack(fill=BOTH, expand=1)
try:
    tk.iconbitmap(resource_path("weather_forecast_SU6_icon.ico"))
except Exception as e:
    print(f"Failed to load icon: {e}")

my_canvas = Canvas(main_frame)
my_canvas.pack(side=LEFT, fill=BOTH, expand=1)
scrollbar = ttk.Scrollbar(main_frame, orient=VERTICAL, command=my_canvas.yview)
scrollbar.pack(side=RIGHT, fill=Y)
my_canvas.configure(yscrollcommand=scrollbar.set)
my_canvas.bind('<Configure>', lambda e: my_canvas.configure(scrollregion=my_canvas.bbox("all")))

second_frame = Frame(my_canvas, bg="#3E5879")
my_canvas.create_window((0, 0), window=second_frame, anchor="nw")


def on_mouse_wheel(event):
    if event.delta:
        my_canvas.yview_scroll(-1 * int(event.delta / 120), "units")


tk.bind_all("<MouseWheel>", on_mouse_wheel) 


def fetch_weather():
    forecast = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": LATITUDE,
            "longitude": LONGITUDE,
            "timezone": "auto",
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,"
                       "weather_code,wind_speed_10m,surface_pressure,precipitation",
            "hourly": "temperature_2m,weather_code,precipitation_probability",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,"
                     "precipitation_probability_max",
            "forecast_days": 6,
        },
        timeout=10,
    ).json()
    air = requests.get(
        "https://air-quality-api.open-meteo.com/v1/air-quality",
        params={"latitude": LATITUDE, "longitude": LONGITUDE,
                "current": "us_aqi", "timezone": "auto"},
        timeout=10,
    ).json()
    return forecast, air


try:
    weather, air_quality = fetch_weather()
except Exception as e:
    msg = Label(second_frame, text=f"Failed to load weather data:\n{e}",
                font=("Arial", 16), bg="#3E5879", fg="white", wraplength=460,
                justify=LEFT, padx=20, pady=20)
    msg.pack()
    tk.mainloop()
    sys.exit()


WEATHER_CODES = {
    0: ("Clear sky", "sun.png"),
    1: ("Mainly clear", "sun.png"),
    2: ("Partly cloudy", "cloudy-day.png"),
    3: ("Overcast", "cloudy-day.png"),
    45: ("Fog", "cloudy-day.png"),
    48: ("Rime fog", "cloudy-day.png"),
    51: ("Light drizzle", "rainy.png"),
    53: ("Drizzle", "rainy.png"),
    55: ("Dense drizzle", "rainy.png"),
    56: ("Freezing drizzle", "rainy.png"),
    57: ("Freezing drizzle", "rainy.png"),
    61: ("Light rain", "rainy.png"),
    63: ("Rain", "rainy-day.png"),
    65: ("Heavy rain", "rainy-day.png"),
    66: ("Freezing rain", "rainy.png"),
    67: ("Heavy freezing rain", "rainy-day.png"),
    71: ("Light snow", "cloudy-day.png"),
    73: ("Snow", "cloudy-day.png"),
    75: ("Heavy snow", "cloudy-day.png"),
    77: ("Snow grains", "cloudy-day.png"),
    80: ("Light showers", "rainy-day.png"),
    81: ("Showers", "rainy-day.png"),
    82: ("Violent showers", "extreme-weather.png"),
    85: ("Snow showers", "cloudy-day.png"),
    86: ("Heavy snow showers", "cloudy-day.png"),
    95: ("Thunderstorm", "extreme-weather.png"),
    96: ("Thunderstorm with hail", "extreme-weather.png"),
    99: ("Thunderstorm with hail", "extreme-weather.png"),
}


def describe_code(code):
    return WEATHER_CODES.get(code, ("Cloudy", "cloudy-day.png"))


current = weather["current"]
phrase, icon_file = describe_code(current["weather_code"])
temp_text = f"{round(current['temperature_2m'])}°"



segment1 = Frame(second_frame, bg="#aed1e1")
segment1.pack(anchor="w", fill=X)

condition_icon = PhotoImage(file=resource_path(icon_file)).subsample(3, 3)
icon_label = Label(segment1, image=condition_icon, bg="#aed1e1")
temp_frame = Frame(segment1, bg="#aed1e1")

title_label = Label(temp_frame, text=temp_text, font=("Arial", 85), bg="#aed1e1", fg="#213555")
title2_label = Label(temp_frame, text=f"{LOCATION_NAME}\n{phrase}",
                     font=("Arial", 24), bg="#aed1e1", fg="#4A628A", justify=LEFT)

icon_label.pack(side=LEFT, padx=10, pady=10)
temp_frame.pack(side=LEFT, padx=10, pady=10, fill=Y)
title_label.pack(anchor="w")
title2_label.pack(anchor="w", pady=5)


segment2 = Frame(second_frame, bg="#9AA6B2")
segment2.pack(anchor="w", fill=X)

aqi = int(air_quality["current"]["us_aqi"])


def get_aqi_color(value):
    colors = [
        (50, "#00FF00"),
        (100, "#FFFF00"),
        (150, "#FFA500"),
        (200, "#FF0000"),
        (300, "#800080"),
    ]
    for limit, color in colors:
        if value <= limit:
            return color
    return "#7E0023"  # Hazardous (above 300)


def get_aqi_text(value):
    if value <= 50:
        return "Good", "Air quality is satisfactory and poses little or no risk."
    if value <= 100:
        return "Moderate", "Air quality is acceptable for most people."
    if value <= 150:
        return "Unhealthy for Sensitive Groups", "Sensitive groups may experience health effects."
    if value <= 200:
        return "Unhealthy", "Everyone may begin to experience health effects."
    if value <= 300:
        return "Very Unhealthy", "Health alert: everyone may experience serious effects."
    return "Hazardous", "Health warning of emergency conditions."


def draw_circular_progress(canvas, center, radius, start_angle, completion_ratio):
    color = get_aqi_color(aqi)

    canvas.create_arc(
        center[0] - radius, center[1] - radius,
        center[0] + radius, center[1] + radius,
        extent=359.9999,
        style="arc",
        outline="light gray",
        width=9,
    )
    canvas.create_arc(
        center[0] - radius, center[1] - radius,
        center[0] + radius, center[1] + radius,
        start=start_angle,
        extent=(359.999) * completion_ratio,
        style="arc",
        outline=color,
        width=10,
    )
    canvas.create_text(
        center[0], center[1],
        text=str(aqi),
        font=("Arial", 24),
        fill="black",
    )


severity, severity_desc = get_aqi_text(aqi)

text = Label(segment2, text="Air Quality Index", bg="#9AA6B2", font=("Arial", 27))
text.pack(anchor="w", padx=10, pady=10)

air_icon = Canvas(segment2, width=180, height=180, highlightthickness=0, bg="#9AA6B2")
air_icon.pack(side=LEFT, anchor="n")

label_frame = Frame(segment2, bg="#9AA6B2")
label_frame.pack(side=LEFT)

labelg = Label(label_frame, text=severity, bg="#9AA6B2", font=("Arial", 25),
               fg="#002033", wraplength=300, justify=LEFT)
labelg.pack(anchor="sw")

label2 = Label(label_frame, text=severity_desc, bg="#9AA6B2", font=("consolas", 14),
               wraplength=300, justify=LEFT)
label2.pack(anchor="nw", pady=10)

draw_circular_progress(
    canvas=air_icon,
    center=(100, 100),
    radius=60,
    start_angle=90,
    completion_ratio=min(aqi / 300, 1.0),
)


def add_image(icon_index):
    file = resource_path(f"icon{icon_index}.png")
    return PhotoImage(file=file).subsample(11, 11)


details = [
    ("Feels Like", f"{round(current['apparent_temperature'])}°", 0),
    ("Humidity", f"{current['relative_humidity_2m']}%", 1),
    ("Wind", f"{current['wind_speed_10m']} km/h", 2),
    ("Pressure", f"{round(current['surface_pressure'])} hPa", 4),
    ("Precipitation", f"{current['precipitation']} mm", 5),
]

segment3 = Frame(second_frame, bg="#3E5879")
segment3.pack(anchor="w", fill=X, pady=10)

labe = Label(segment3, text="Current Conditions", font=("Arial", 27), bg="#3E5879", fg="white")
labe.pack(anchor="nw", padx=10, pady=10)

framww = Frame(segment3, bg="#3E5879")
framww.pack(anchor="w", pady=10)

for label_text, value_text, icon_index in details:
    img = add_image(icon_index)
    info_label = Label(framww, image=img, compound=LEFT,
                       text=f"  {label_text} : {value_text}", font=("Arial", 23),
                       anchor="w", justify=LEFT, bg="#3E5879", fg="#D6E0EA")
    info_label.image = img  # prevent garbage collection
    info_label.pack(anchor="w", padx=20, pady=7)



hourly = weather["hourly"]
now_iso = current["time"]
start = next((i for i, t in enumerate(hourly["time"]) if t > now_iso), 0)
hour_slice = slice(start, start + 5)

segment4 = Frame(second_frame, bg="#9AA6B2")
segment4.pack(anchor="w", fill=X)

lable = Label(segment4, text="Hourly Forecast", font=("Arial", 27), bg="#9AA6B2")
lable.grid(row=1, column=0, columnspan=3, sticky="w", padx=10, pady=10)

water_icon = PhotoImage(file=resource_path("heavy-rain.png")).subsample(17, 17)

for row, (t, temp, pop) in enumerate(zip(
        hourly["time"][hour_slice],
        hourly["temperature_2m"][hour_slice],
        hourly["precipitation_probability"][hour_slice]), start=2):

    hour = datetime.fromisoformat(t).strftime("%H:%M")
    t_lbl = Label(segment4, text=hour, font=("Arial", 20), bg="#9AA6B2", anchor="w", fg="#363636")
    f_lbl = Label(segment4, text=f"{round(temp)}°", font=("Arial", 37), bg="#9AA6B2", fg="#007df6")
    r_lbl = Label(segment4, text=f"  {pop}%", font=("Arial", 23), bg="#9AA6B2",
                  image=water_icon, compound=LEFT, fg="#C9E6F0")
    t_lbl.grid(row=row, column=0, padx=35, pady=22, sticky="w")
    f_lbl.grid(row=row, column=1, padx=25, pady=22)
    r_lbl.grid(row=row, column=2, padx=25, pady=22)



daily = weather["daily"]

segment5 = Frame(second_frame, bg="#3E5879")
segment5.pack(anchor="w", fill=X)

lable = Label(segment5, text="Daily Forecast", font=("Arial", 27), bg="#3E5879", fg="white")
lable.grid(row=1, column=0, columnspan=3, sticky="w", padx=10, pady=10)

water_icon1 = PhotoImage(file=resource_path("heavy-rain.png")).subsample(17, 17)

for row, (date, tmax, tmin, pop) in enumerate(zip(
        daily["time"][1:6],
        daily["temperature_2m_max"][1:6],
        daily["temperature_2m_min"][1:6],
        daily["precipitation_probability_max"][1:6]), start=2):

    day = datetime.fromisoformat(date).strftime("%a")
    t_lbl = Label(segment5, text=day, font=("Arial", 20), bg="#3E5879", anchor="w", fg="#d3ddde")
    f_lbl = Label(segment5, text=f"{round(tmax)}° / {round(tmin)}°",
                  font=("Arial", 24), bg="#3E5879", fg="#bbdeff")
    r_lbl = Label(segment5, text=f"  {pop}%", font=("Arial", 22), bg="#3E5879",
                  image=water_icon1, compound=LEFT, fg="#b4cfd8")
    t_lbl.grid(row=row, column=0, padx=30, pady=22, sticky="w")
    f_lbl.grid(row=row, column=1, padx=20, pady=22)
    r_lbl.grid(row=row, column=2, padx=50, pady=22)


footer = Frame(second_frame, bg="#28444d")
footer.pack(anchor="w", fill=BOTH)
Label(footer, text="Source: Open-Meteo", font=("Arial", 13),
      bg="#28444d", fg="white").grid(row=1, column=0, padx=10, pady=5)

tk.mainloop()
