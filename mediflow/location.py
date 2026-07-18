"""
Location module - Finds nearby medical facilities (pharmacies, labs, hospitals)
"""

import logging
from typing import List, Dict, Optional
import json
from math import radians, cos, sin, asin, sqrt

logger = logging.getLogger(__name__)


# Sample facility data (production would use real database/API)
FACILITIES_DATABASE = {
    "pharmacies": [
        {
            "id": "pharm_001",
            "name": "City Pharmacy",
            "type": "pharmacy",
            "address": "123 Main St, Downtown",
            "latitude": 40.7128,
            "longitude": -74.0060,
            "phone": "+1-555-0101",
            "hours": "9:00 AM - 10:00 PM",
            "services": ["prescription", "otc_medicines", "health_consultation"],
            "rating": 4.5,
            "reviews": 142,
            "available_medicines": ["aspirin", "ibuprofen", "metformin", "lisinopril"],
        },
        {
            "id": "pharm_002",
            "name": "MedCare Pharmacy",
            "type": "pharmacy",
            "address": "456 Oak Ave, Midtown",
            "latitude": 40.7580,
            "longitude": -73.9855,
            "phone": "+1-555-0102",
            "hours": "8:00 AM - 11:00 PM",
            "services": ["prescription", "otc_medicines", "vaccine_consultation"],
            "rating": 4.7,
            "reviews": 189,
            "available_medicines": ["warfarin", "atorvastatin", "amoxicillin", "insulin"],
        },
        {
            "id": "pharm_003",
            "name": "QuickMeds Pharmacy",
            "type": "pharmacy",
            "address": "789 Pine Rd, Uptown",
            "latitude": 40.7614,
            "longitude": -73.9776,
            "phone": "+1-555-0103",
            "hours": "10:00 AM - 9:00 PM",
            "services": ["prescription", "home_delivery"],
            "rating": 4.3,
            "reviews": 97,
            "available_medicines": ["aspirin", "metformin", "fluoxetine", "omeprazole"],
        },
    ],
    "hospitals": [
        {
            "id": "hosp_001",
            "name": "Central Medical Hospital",
            "type": "hospital",
            "address": "100 Hospital Blvd, Medical District",
            "latitude": 40.7489,
            "longitude": -73.9680,
            "phone": "+1-555-1101",
            "emergency": "+1-555-9999",
            "hours": "24/7",
            "services": [
                "emergency", "cardiology", "internal_medicine", "pulmonology",
                "gastroenterology", "infectious_disease", "psychiatry"
            ],
            "specialties": ["Cardiology", "Endocrinology", "Psychiatry"],
            "beds": 400,
            "rating": 4.6,
            "reviews": 523,
        },
        {
            "id": "hosp_002",
            "name": "St. Hope Hospital",
            "type": "hospital",
            "address": "200 Healthcare Way, North District",
            "latitude": 40.8088,
            "longitude": -73.9482,
            "phone": "+1-555-1102",
            "emergency": "+1-555-8888",
            "hours": "24/7",
            "services": [
                "emergency", "cardiology", "general_medicine", "orthopedics",
                "neurology", "rheumatology"
            ],
            "specialties": ["Rheumatology", "Neurology", "Cardiology"],
            "beds": 350,
            "rating": 4.4,
            "reviews": 412,
        },
        {
            "id": "hosp_003",
            "name": "Wellness Medical Center",
            "type": "hospital",
            "address": "300 Health Plaza, East Side",
            "latitude": 40.7282,
            "longitude": -73.7949,
            "phone": "+1-555-1103",
            "emergency": "+1-555-7777",
            "hours": "24/7",
            "services": [
                "emergency", "general_medicine", "pulmonology", "gastroenterology",
                "infectious_disease", "pain_management"
            ],
            "specialties": ["Pulmonology", "Gastroenterology", "Pain Management"],
            "beds": 300,
            "rating": 4.5,
            "reviews": 389,
        },
    ],
    "diagnostic_labs": [
        {
            "id": "lab_001",
            "name": "Precise Labs",
            "type": "lab",
            "address": "150 Science St, Research Park",
            "latitude": 40.7505,
            "longitude": -73.9972,
            "phone": "+1-555-2101",
            "hours": "7:00 AM - 6:00 PM",
            "services": ["blood_test", "pathology", "imaging", "home_collection"],
            "tests_available": ["CBC", "liver_function", "renal_function", "glucose", "INR"],
            "rating": 4.7,
            "reviews": 267,
            "turnaround_hours": 24,
        },
        {
            "id": "lab_002",
            "name": "HealthCheck Diagnostics",
            "type": "lab",
            "address": "250 Tech Blvd, Innovation District",
            "latitude": 40.7549,
            "longitude": -73.9840,
            "phone": "+1-555-2102",
            "hours": "6:30 AM - 7:00 PM",
            "services": ["blood_test", "ultrasound", "xray", "ct_scan", "home_collection"],
            "tests_available": ["CBC", "lipid_profile", "thyroid_function", "glucose", "INR", "PT"],
            "rating": 4.6,
            "reviews": 234,
            "turnaround_hours": 12,
        },
        {
            "id": "lab_003",
            "name": "Diagnostic Excellence",
            "type": "lab",
            "address": "350 Medical Ln, Health Quarter",
            "latitude": 40.7614,
            "longitude": -73.9776,
            "phone": "+1-555-2103",
            "hours": "7:00 AM - 5:00 PM",
            "services": ["blood_test", "imaging", "home_collection"],
            "tests_available": ["CBC", "liver_function", "renal_function", "glucose"],
            "rating": 4.4,
            "reviews": 156,
            "turnaround_hours": 24,
        },
    ],
}


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate distance between two coordinates in kilometers
    
    Args:
        lat1, lon1: First coordinate
        lat2, lon2: Second coordinate
    
    Returns:
        Distance in kilometers
    """
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    c = 2 * asin(sqrt(a))
    r = 6371  # Radius of earth in kilometers
    
    return c * r


def find_nearby_facilities(
    latitude: float,
    longitude: float,
    facility_type: Optional[str] = None,
    radius_km: float = 5.0,
    limit: int = 10,
) -> Dict:
    """
    Find nearby medical facilities
    
    Args:
        latitude: User's latitude
        longitude: User's longitude
        facility_type: "pharmacy", "hospital", "lab", or None (all)
        radius_km: Search radius in kilometers
        limit: Maximum number of results
    
    Returns:
        Dictionary with nearby facilities
    """
    nearby = []
    
    # Determine which facility types to search
    if facility_type:
        facility_types = [facility_type]
    else:
        facility_types = ["pharmacies", "hospitals", "diagnostic_labs"]
    
    # Search through all facility types
    for ftype in facility_types:
        if ftype not in FACILITIES_DATABASE:
            continue
        
        for facility in FACILITIES_DATABASE[ftype]:
            distance = haversine_distance(
                latitude,
                longitude,
                facility.get("latitude", 0),
                facility.get("longitude", 0)
            )
            
            # Check if within radius
            if distance <= radius_km:
                facility_copy = facility.copy()
                facility_copy["distance_km"] = round(distance, 2)
                nearby.append(facility_copy)
    
    # Sort by distance
    nearby.sort(key=lambda x: x["distance_km"])
    
    # Limit results
    nearby = nearby[:limit]
    
    return {
        "user_location": {
            "latitude": latitude,
            "longitude": longitude,
        },
        "search_radius_km": radius_km,
        "facilities_found": len(nearby),
        "facilities": nearby,
    }


def find_pharmacies(
    latitude: float,
    longitude: float,
    radius_km: float = 5.0,
    limit: int = 5,
) -> Dict:
    """Find nearby pharmacies"""
    return find_nearby_facilities(latitude, longitude, "pharmacies", radius_km, limit)


def find_hospitals(
    latitude: float,
    longitude: float,
    radius_km: float = 10.0,
    limit: int = 5,
) -> Dict:
    """Find nearby hospitals"""
    return find_nearby_facilities(latitude, longitude, "hospitals", radius_km, limit)


def find_diagnostic_labs(
    latitude: float,
    longitude: float,
    radius_km: float = 5.0,
    limit: int = 5,
) -> Dict:
    """Find nearby diagnostic labs"""
    return find_nearby_facilities(latitude, longitude, "diagnostic_labs", radius_km, limit)


def find_facilities_by_specialty(
    specialty: str,
    latitude: float,
    longitude: float,
    radius_km: float = 10.0,
) -> Dict:
    """
    Find hospitals that offer specific specialty
    
    Args:
        specialty: Medical specialty (e.g., "Cardiology")
        latitude: User's latitude
        longitude: User's longitude
        radius_km: Search radius
    
    Returns:
        Dictionary with matching hospitals
    """
    specialist_hospitals = []
    
    for hospital in FACILITIES_DATABASE["hospitals"]:
        specialties = hospital.get("specialties", [])
        
        if specialty.lower() in [s.lower() for s in specialties]:
            distance = haversine_distance(
                latitude,
                longitude,
                hospital.get("latitude", 0),
                hospital.get("longitude", 0)
            )
            
            if distance <= radius_km:
                hospital_copy = hospital.copy()
                hospital_copy["distance_km"] = round(distance, 2)
                specialist_hospitals.append(hospital_copy)
    
    # Sort by distance
    specialist_hospitals.sort(key=lambda x: x["distance_km"])
    
    return {
        "specialty": specialty,
        "user_location": {
            "latitude": latitude,
            "longitude": longitude,
        },
        "search_radius_km": radius_km,
        "hospitals_found": len(specialist_hospitals),
        "hospitals": specialist_hospitals,
    }


def find_24h_pharmacies(
    latitude: float,
    longitude: float,
    radius_km: float = 5.0,
) -> Dict:
    """Find 24-hour pharmacies"""
    result = find_pharmacies(latitude, longitude, radius_km)
    
    # Filter for 24-hour operations
    result["facilities"] = [
        f for f in result["facilities"]
        if "24" in f.get("hours", "").upper() or "24h" in f.get("hours", "").lower()
    ]
    result["facilities_found"] = len(result["facilities"])
    
    return result


def get_facility_summary(facilities_dict: Dict) -> str:
    """Get human-readable summary of facilities"""
    facilities = facilities_dict.get("facilities", [])
    found = facilities_dict.get("facilities_found", 0)
    
    if not facilities:
        return f"No facilities found in search radius"
    
    summary = f"Found {found} Nearby Facilities\n"
    summary += "=" * 50 + "\n\n"
    
    for i, facility in enumerate(facilities, 1):
        name = facility.get("name", "Unknown")
        ftype = facility.get("type", "facility").replace("_", " ").title()
        distance = facility.get("distance_km", "?")
        rating = facility.get("rating", "N/A")
        phone = facility.get("phone", "N/A")
        address = facility.get("address", "N/A")
        
        summary += f"{i}. {name}\n"
        summary += f"   Type: {ftype}\n"
        summary += f"   Distance: {distance} km\n"
        summary += f"   Rating: ⭐ {rating}\n"
        summary += f"   Phone: {phone}\n"
        summary += f"   Address: {address}\n"
        
        if "hours" in facility:
            summary += f"   Hours: {facility['hours']}\n"
        
        summary += "\n"
    
    return summary


def get_top_rated_facility(facilities_dict: Dict) -> Optional[Dict]:
    """Get highest rated facility"""
    facilities = facilities_dict.get("facilities", [])
    
    if not facilities:
        return None
    
    return max(facilities, key=lambda x: x.get("rating", 0))


def get_closest_facility(facilities_dict: Dict) -> Optional[Dict]:
    """Get closest facility"""
    facilities = facilities_dict.get("facilities", [])
    
    if not facilities:
        return None
    
    return min(facilities, key=lambda x: x.get("distance_km", float("inf")))
