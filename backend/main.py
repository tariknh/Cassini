from fastapi import FastAPI, Request
from pydantic import BaseModel
import httpx
from fastapi.middleware.cors import CORSMiddleware
import random
import json

app = FastAPI()

# Allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variable to store the latest KINEIS IoT reading
latest_iot_moisture = 75.0 

# KINEIS Webhook endpoint
@app.post("/api/iot-webhook")
async def receive_kineis_data(request: Request):
    global latest_iot_moisture
    data = await request.json()
    # Parse this based on how KINEIS formats the JSON
    print(f"Received IoT Data: {data}")
    # Assume data contains {"moisture": 85}
    latest_iot_moisture = data.get("moisture", latest_iot_moisture)
    return {"status": "success"}

@app.get("/api/risk-scores")
async def get_risk_scores():
    # 1. Fetch real Weather Forecast (Oslo coordinates as example)
    lat, lon = 59.9139, 10.7522 
    weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&daily=precipitation_sum&timezone=Europe/Berlin"
    
    async with httpx.AsyncClient() as client:
        resp = await client.get(weather_url)
        weather_data = resp.json()
        
    # Get tomorrow's forecasted rain in mm
    forecast_rain = weather_data['daily']['precipitation_sum'][1]
    
    # 2. READ REAL SENTINEL-1 DATA FROM OPENEO CACHE
    try:
        with open("copernicus_cache.json", "r") as f:
            cache_data = json.load(f)
            satellite_moisture = cache_data.get("satellite_moisture_pct", 50.0)
    except FileNotFoundError:
        # Fallback just in case the openEO script hasn't run yet
        satellite_moisture = 50.0
    
    # 3. Calculate Risk logic
    # Base risk combines satellite soil moisture and forecasted rain
    risk_score = (satellite_moisture * 0.5) + (min(forecast_rain, 50) * 1.5)
    
    # Cap at 100%
    risk_score = min(round(risk_score, 1), 100.0)
    
    # Define Outfall locations (Hardcoded for MVP)
    outfalls = [
        {"id": 1, "name": "Central River Outfall A", "lat": 59.9130, "lng": 10.7500, "risk": risk_score, "type": "combined_sewer"},
        {"id": 2, "name": "East Bank Outfall B", "lat": 59.9150, "lng": 10.7600, "risk": risk_score - 15, "type": "combined_sewer"},
        {"id": 3, "name": "KINEIS IoT Monitored Outfall", "lat": 59.9100, "lng": 10.7450, "risk": (latest_iot_moisture*0.5) + (min(forecast_rain, 50) * 1.5), "type": "sensor_equipped"}
    ]
    
    return {
        "city": "Oslo",
        "forecast_rain_mm": forecast_rain,
        "satellite_moisture_pct": satellite_moisture,
        "latest_iot_moisture_pct": latest_iot_moisture,
        "outfalls": outfalls
    }
