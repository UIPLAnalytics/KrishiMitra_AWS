"""
Krishhi Mitraa - Weather Tool (Bedrock Agent Action Group)
Provides weather forecasts and farming recommendations
"""

import json
import urllib3
from datetime import datetime

http = urllib3.PoolManager()

# Open-Meteo API - FREE, no API key required!
WEATHER_API = 'https://api.open-meteo.com/v1/forecast'
GEOCODING_API = 'https://geocoding-api.open-meteo.com/v1/search'

def lambda_handler(event, context):
    print(f"Event: {json.dumps(event)}")
    
    try:
        parameters = event.get('parameters', [])
        location = None
        
        for param in parameters:
            if param['name'] == 'location':
                location = param['value']
                break
        
        if not location:
            location = "Pune"
        
        # Get coordinates for location
        try:
            geo_url = f"{GEOCODING_API}?name={location}&count=1&language=en&format=json"
            geo_response = http.request('GET', geo_url)
            
            if geo_response.status == 200:
                geo_data = json.loads(geo_response.data.decode('utf-8'))
                
                if geo_data.get('results'):
                    result_data = geo_data['results'][0]
                    lat = result_data['latitude']
                    lon = result_data['longitude']
                    city_name = result_data['name']
                    
                    # Get weather data
                    weather_url = f"{WEATHER_API}?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m&daily=temperature_2m_max,temperature_2m_min,weather_code,precipitation_sum&timezone=Asia/Kolkata"
                    weather_response = http.request('GET', weather_url)
                    print(weather_response.status)
                    if weather_response.status == 200:
                        weather_data = json.loads(weather_response.data.decode('utf-8'))
                        result = format_weather_response(weather_data, city_name)
                    else:
                        result = f"Unable to fetch weather data for {location}"
                else:
                    result = f"Location '{location}' not found. Please try another city name."
            else:
                result = f"Unable to find location: {location}"
                
        except Exception as e:
            print(f"API Error: {e}")
            result = f"Weather service temporarily unavailable for {location}. Please try again."
        
        return {
            'response': {
                'actionGroup': event['actionGroup'],
                'apiPath': event['apiPath'],
                'httpMethod': event['httpMethod'],
                'httpStatusCode': 200,
                'responseBody': {
                    'application/json': {
                        'body': json.dumps({'result': result})
                    }
                }
            }
        }
        
    except Exception as e:
        print(f"Error: {e}")
        return {
            'response': {
                'actionGroup': event['actionGroup'],
                'apiPath': event['apiPath'],
                'httpMethod': event['httpMethod'],
                'httpStatusCode': 500,
                'responseBody': {
                    'application/json': {
                        'body': json.dumps({'error': str(e)})
                    }
                }
            }
        }

def format_weather_response(weather_data, city_name):
    """Format weather data into readable response"""
    current = weather_data.get('current', {})
    daily = weather_data.get('daily', {})
    
    temp = current.get('temperature_2m', 0)
    humidity = current.get('relative_humidity_2m', 0)
    wind_speed = current.get('wind_speed_10m', 0)
    weather_code = current.get('weather_code', 0)
    
    condition = get_weather_description(weather_code)
    
    # Format daily forecast
    forecast_lines = []
    for i in range(min(7, len(daily.get('time', [])))):
        date = daily['time'][i]
        temp_max = daily['temperature_2m_max'][i]
        temp_min = daily['temperature_2m_min'][i]
        precip = daily.get('precipitation_sum', [0]*7)[i]
        day_code = daily['weather_code'][i]
        day_condition = get_weather_description(day_code)
        
        forecast_lines.append(f"{date}: {temp_min:.1f}°C - {temp_max:.1f}°C, {day_condition}, Rain: {precip}mm")
    
    # Generate farming recommendations
    recommendations = get_farming_recommendations(temp, humidity, weather_code, daily.get('precipitation_sum', [0])[0])
    
    result = f"""🌤️ Real-Time Weather for {city_name}:

📅 Current Conditions ({datetime.now().strftime('%Y-%m-%d %H:%M')}):
🌡️ Temperature: {temp:.1f}°C
💧 Humidity: {humidity}%
🌤️ Conditions: {condition}
💨 Wind Speed: {wind_speed:.1f} km/h

7-Day Forecast:
{chr(10).join(forecast_lines)}

🌾 Farming Recommendations:
{recommendations}

📡 Data Source: Open-Meteo (Real-time)"""
    
    return result

def get_weather_description(code):
    """Convert weather code to description"""
    weather_codes = {
        0: 'Clear sky',
        1: 'Mainly clear',
        2: 'Partly cloudy',
        3: 'Overcast',
        45: 'Foggy',
        48: 'Depositing rime fog',
        51: 'Light drizzle',
        53: 'Moderate drizzle',
        55: 'Dense drizzle',
        61: 'Slight rain',
        63: 'Moderate rain',
        65: 'Heavy rain',
        71: 'Slight snow',
        73: 'Moderate snow',
        75: 'Heavy snow',
        77: 'Snow grains',
        80: 'Slight rain showers',
        81: 'Moderate rain showers',
        82: 'Violent rain showers',
        85: 'Slight snow showers',
        86: 'Heavy snow showers',
        95: 'Thunderstorm',
        96: 'Thunderstorm with slight hail',
        99: 'Thunderstorm with heavy hail'
    }
    return weather_codes.get(code, 'Unknown')

def get_farming_recommendations(temp, humidity, weather_code, precipitation):
    """Generate farming recommendations"""
    recommendations = []
    
    if temp > 35:
        recommendations.append("⚠️ High temperature - Ensure adequate irrigation")
        recommendations.append("✅ Water crops early morning or evening")
    elif temp < 15:
        recommendations.append("⚠️ Cool weather - Protect sensitive crops")
    else:
        recommendations.append("✅ Temperature favorable for farming")
    
    if humidity > 80:
        recommendations.append("⚠️ High humidity - Monitor for fungal diseases")
    elif humidity < 40:
        recommendations.append("⚠️ Low humidity - Increase irrigation")
    else:
        recommendations.append("✅ Humidity levels are good")
    
    if weather_code >= 61 and weather_code <= 82:
        recommendations.append("🌧️ Rain expected - Postpone spraying")
        recommendations.append("✅ Good for soil moisture")
    elif weather_code >= 95:
        recommendations.append("⚠️ Thunderstorm alert - Secure equipment")
    else:
        recommendations.append("✅ Good conditions for field operations")
    
    if precipitation > 10:
        recommendations.append("⚠️ Heavy rain expected - Ensure drainage")
    
    return chr(10).join(recommendations)

