import requests
import os

# For demonstration, we'll use a mock weather service if no API key is provided
# You can get a free API key at https://openweathermap.org/api
API_KEY = os.getenv('OPENWEATHER_API_KEY', 'MOCK_KEY')

def get_weather_data(location):
    if API_KEY == 'MOCK_KEY':
        # Mocking data if no key is set
        return {
            "temperature": 28,
            "humidity": 65,
            "condition": "Cloudy",
            "rain_chance": 30,
            "wind_speed": 12,
            "description": "Scattered clouds with moderate humidity."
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
