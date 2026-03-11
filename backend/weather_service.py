import requests
import os

# For demonstration, we'll use a mock weather service if no API key is provided
# You can get a free API key at https://openweathermap.org/api
API_KEY = os.getenv('OPENWEATHER_API_KEY', 'MOCK_KEY')

def get_weather_data(location):
    if API_KEY == 'MOCK_KEY':
        # Mocking data if no key is set using a simple hash to make it different for each city
        city_hash = sum(ord(c) for c in location.lower())
        temp = 20 + (city_hash % 20)  # Between 20 and 39
        hum = 40 + (city_hash % 50)   # Between 40 and 89
        rain = (city_hash % 10) * 10  # Between 0 and 90
        cond_idx = city_hash % 4
        conditions = ["Cloudy", "Sunny", "Rainy", "Clear"]
        
        return {
            "temperature": temp,
            "humidity": hum,
            "condition": conditions[cond_idx],
            "rain_chance": rain,
            "wind_speed": 5 + (city_hash % 20),
            "description": f"Currently {conditions[cond_idx].lower()} with {hum}% humidity."
        }
    
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={location}&appid={API_KEY}&units=metric"
        response = requests.get(url)
        data = response.json()
        
        if response.status_code == 200:
            return {
                "temperature": data['main']['temp'],
                "humidity": data['main']['humidity'],
                "condition": data['weather'][0]['main'],
                "rain_chance": data.get('pop', 0) * 100 if 'pop' in data else 20, 
                "wind_speed": data['wind']['speed'],
                "description": data['weather'][0]['description']
            }
        else:
            return {"error": data.get('message', 'Unknown error')}
    except Exception as e:
        return {"error": str(e)}

def get_weather_by_loc(lat, lon):
    if API_KEY == 'MOCK_KEY':
        # Default mock for specific location
        return {
            "temperature": 26, # A nice average
            "humidity": 75,
            "rainfall": 150 # Simulated rainfall in mm for crop model 
        }
    
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
        response = requests.get(url)
        data = response.json()
        if response.status_code == 200:
            # We're calculating rainfall prob/amount roughly based on clouds or weather type if not directly available
            rainfall_est = 50
            if 'rain' in data and '1h' in data['rain']:
                rainfall_est = data['rain']['1h'] * 24 # rough daily est
            elif data['clouds']['all'] > 70:
                rainfall_est = 130 # High rainfall est
                
            return {
                "temperature": data['main']['temp'],
                "humidity": data['main']['humidity'],
                "rainfall": rainfall_est
            }
        else:
            return {"error": data.get('message', 'Unknown error')}
    except Exception as e:
        return {"error": str(e)}

def get_advisory(weather):
    if "error" in weather:
        return ["Weather service unavailable. Please check your connection."]
    
    advisories = []
    temp = weather['temperature']
    humidity = weather['humidity']
    rain = weather['rain_chance']
    
    if rain > 60:
        advisories.append("🌧️ Avoid spraying pesticides or applying fertilizers today; high chance of rain.")
    elif rain > 30:
        advisories.append("🌥️ Light rain expected. Plan your outdoor activities accordingly.")
        
    if humidity > 80:
        advisories.append("🌫️ High humidity detected. Increased risk of fungal diseases like Powdery Mildew.")
    
    if temp > 35:
        advisories.append("🔥 High temperatures. Ensure adequate irrigation during evening or early morning.")
    elif temp < 15:
        advisories.append("❄️ Cool weather. Growth may be slow for tropical crops.")
        
    if not advisories:
        advisories.append("✅ Weather looks optimal for standard farming activities.")
        
    return advisories
