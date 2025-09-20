import googlemaps
from datetime import datetime
from flask import current_app
from haversine import haversine, Unit

# --- Data for our simulation ---
# In a real app, this would be in a database
HOSPITAL_LOCATIONS = {
    "HOSP_CHENNAI_01": (13.0827, 80.2707),
    "HOSP_CHENNAI_02": (13.0674, 80.2376),
    "HOSP_MAIN_01": (12.9716, 77.5946),   # Bengaluru
    "HOSP_MAIN_02": (12.9293, 77.6221),
    "HOSP_MAIN_03": (13.0031, 77.5898),
    "HOSP_DELHI_01": (28.7041, 77.1025),    # Delhi
    "HOSP_MUMBAI_01": (19.0760, 72.8777)   # Mumbai
}

AIRPORT_LOCATIONS = {
    "CHENNAI": (12.9941, 80.1709), # MAA
    "BENGALURU": (13.1986, 77.7066), # BLR
    "DELHI": (28.5562, 77.1000), # DEL
    "MUMBAI": (19.0896, 72.8656) # BOM
}

# A simple mapping from hospital ID to its nearest major airport city
HOSPITAL_TO_AIRPORT = {
    "HOSP_CHENNAI_01": "CHENNAI",
    "HOSP_CHENNAI_02": "CHENNAI",
    "HOSP_MAIN_01": "BENGALURU",
    "HOSP_MAIN_02": "BENGALURU",
    "HOSP_MAIN_03": "BENGALURU",
    "HOSP_DELHI_01": "DELHI",
    "HOSP_MUMBAI_01": "MUMBAI"
}

# --- Agent Logic ---

def _get_driving_time(gmaps, origin_coords, destination_coords):
    """Helper function to get driving directions."""
    try:
        now = datetime.now()
        directions = gmaps.directions(origin_coords, destination_coords, mode="driving", departure_time=now, traffic_model="best_guess")
        if not directions:
            return None
        leg = directions[0]['legs'][0]
        return {
            "travel_time_minutes": round(leg['duration_in_traffic']['value'] / 60),
            "distance": leg['distance']['text']
        }
    except Exception:
        return None

def calculate_logistics(origin_hospital_id, destination_hospital_id):
    api_key = current_app.config['GOOGLE_MAPS_API_KEY']
    if not api_key or api_key == 'YOUR_API_KEY_HERE':
        return {"error": "API key not configured"}
    
    gmaps = googlemaps.Client(key=api_key)
    origin_coords = HOSPITAL_LOCATIONS.get(origin_hospital_id)
    destination_coords = HOSPITAL_LOCATIONS.get(destination_hospital_id)

    if not origin_coords or not destination_coords:
        return {"error": "Hospital location not found"}

    # --- Result 1: Calculate Driving Time ---
    driving_result = _get_driving_time(gmaps, origin_coords, destination_coords)

    # --- Result 2: Calculate Air Travel Time ---
    airlift_result = None
    origin_airport_city = HOSPITAL_TO_AIRPORT.get(origin_hospital_id)
    dest_airport_city = HOSPITAL_TO_AIRPORT.get(destination_hospital_id)

    if origin_airport_city and dest_airport_city and origin_airport_city != dest_airport_city:
        origin_airport_coords = AIRPORT_LOCATIONS[origin_airport_city]
        dest_airport_coords = AIRPORT_LOCATIONS[dest_airport_city]

        # 1. Ground Trip 1 (Hospital -> Airport)
        leg1 = _get_driving_time(gmaps, origin_coords, origin_airport_coords)
        # 2. Ground Trip 2 (Airport -> Hospital)
        leg2 = _get_driving_time(gmaps, dest_airport_coords, destination_coords)

        if leg1 and leg2:
            # 3. Airport Dwell Time (fixed assumption)
            dwell_time_minutes = 90

            # 4. Flight Time
            flight_distance_km = haversine(origin_airport_coords, dest_airport_coords, unit=Unit.KILOMETERS)
            avg_flight_speed_kph = 800
            flight_time_hours = flight_distance_km / avg_flight_speed_kph
            flight_time_minutes = round(flight_time_hours * 60)

            total_air_time = leg1["travel_time_minutes"] + dwell_time_minutes + flight_time_minutes + leg2["travel_time_minutes"]
            airlift_result = {
                "travel_time_minutes": total_air_time,
                "distance": f"{round(flight_distance_km)} km (flight)"
            }

    return {
        "driving": driving_result,
        "airlift": airlift_result
    }