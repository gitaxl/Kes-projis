from dotenv import load_dotenv
import tkinter as tk
from tkinter import messagebox
import requests
import os
import math as m
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# --- Load API key from environment variable
load_dotenv(dotenv_path=".env")
api_key = os.getenv("API_KEY")

# --- iPhone notification
def ios_notification(message):
    topic = 'A97_alerts'
    url = f'https://ntfy.sh/{topic}'
    try:
        response = requests.post(url, data=message.encode("utf-8"))
        if response.status_code != 200:
                print(f'Notification failed: {response.text}')
        else:
            print("Notification sent!")
    except Exception as e:
        print(f"Error sending notification: {e}")

# --- Emoji helper
def weather_emoji(description):
    desc = description.lower()
    if "clear" in desc:
        return "☀️"
    elif "cloud" in desc:
        return "☁️"
    elif "rain" in desc:
        return "🌧️"
    elif "thunder" in desc:
        return "⛈️"
    elif "snow" in desc:
        return "❄️"
    elif "mist" in desc or "fog" in desc:
        return "🌫️"
    else:
        return "🌈"

# --- Function for shutdown with ESC
def on_escape(event=None):
    root.destroy()

# --- Main weather function
def get_weather(event=None):
    city = city_entry.get().strip()
    if not city:
        messagebox.showwarning("Input Error", "Please enter a city name.")
        return
    
    # --- URL to retrieve weather
    weather_url = f'http://api.openweathermap.org/data/2.5/weather?q={city}&units=metric&appid={api_key}'


    try:
        response = requests.get(weather_url)
        response.raise_for_status()
        data_weather = response.json()
        city_name = data_weather['name']
        temp = data_weather['main']['temp']
        temp_rounded = m.floor(temp)
        description = data_weather['weather'][0]['description']
        sunrise = datetime.fromtimestamp(data_weather["sys"]["sunrise"]).strftime('%H:%M')
        sunset = datetime.fromtimestamp(data_weather["sys"]["sunset"]).strftime('%H:%M')
        emoji = weather_emoji(description)

        result = f"It's {temp_rounded}°C in {city_name} {emoji}\n{description.title()}\n Sunrise is {sunrise}\nand\nSunset is {sunset}"
        result_var.set(result)

        ios_notification(result)

    except requests.exceptions.RequestException as e:
        messagebox.showerror("Error", f"Could not retrieve weather:\n{e}")
    except KeyError:
        messagebox.showerror("Error", "Invalid response from API.")

# --- Main forecast functi
def get_forecast(event=None):

    # --- Arrays for plotting
    forecast_array = []
    timestamp_array = []

    # --- Make sure that a city is written
    city = city_entry.get().strip()
    if not city:
        messagebox.showwarning("Input Error", "Please enter a city name.")
        return
    
    # --- URL to retrieve forecast
    forecast_url = f'http://api.openweathermap.org/data/2.5/forecast?q={city}&units=metric&appid={api_key}'

    # --- Main loop for forecast data
    try:
        response_forecast = requests.get(forecast_url)
        data_forecast = response_forecast.json()

        # Clear old arrays
        forecast_array.clear()
        timestamp_array.clear()

        for item in data_forecast['list']:
            temp_forecast=item['main']['temp']
            forecast_array.append(temp_forecast)
            timestamp = item['dt'] 
            timestamp_array.append(datetime.fromtimestamp(int(timestamp)).strftime('%Y-%m-%d %H:%M'))
        
        # --- Create a new matplotlib figure
        plt.style.use('ggplot')
        fig = Figure(figsize=(6, 4), dpi=100)
        ax = fig.add_subplot(111)
        ax.plot(timestamp_array, forecast_array, marker='o')
        ax.set_title(f"Forecast for {city}")
        ax.set_xlabel("Date")
        ax.set_ylabel("Temperature (°C)")
        ax.tick_params(axis='x', rotation=45)

        # --- Clear any old canvas if exists
        global canvas
        try:
            canvas.get_tk_widget().destroy()
        except:
            pass

        # --- Embed in Tkinter
        canvas = FigureCanvasTkAgg(fig, master=root)  # root is your Tk window
        canvas.draw()
        canvas.get_tk_widget().pack(side="top", fill="both", expand=False)

        
        
        
    except requests.exceptions.RequestException as e:
        messagebox.showerror("Error", f"Could not retrieve forecast:\n{e}")
    except KeyError:
        messagebox.showerror("Error", "Invalid response from API.")

# --- Window handling
def center_window(window, width, height):
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2
    window.geometry(f"{width}x{height}+{x}+{y}")

# --- GUI setup
root = tk.Tk()
root.title("Weather App")
root.geometry("600x500")
center_window(root,600,500)
city_entry = tk.Entry(root, font=("Arial", 25))
city_entry.pack(pady=10)

# --- Key Bindings for ESC and Enter
root.bind('<Escape>', on_escape)
root.bind('<Return>', get_weather)

search_btn = tk.Button(root, text="Get Weather", font=("Arial", 25), command=get_weather)
search_btn.pack()

forecast_btn = tk.Button(root, text="Get Forecast", font=("Arial", 25), command=get_forecast)
forecast_btn.pack()

# --- Use StringVar to update result label (Because of some random errors)
result_var = tk.StringVar()
result_label = tk.Label(root, textvariable=result_var, font=("Arial", 25), justify="center", wraplength=280)
result_label.pack(pady=20)

root.mainloop()
