"""
MediFlow Backend - Medical Document Processing and Conflict Detection System
"""

__version__ = "2.0.0"
__author__ = "MediFlow Team"

# Core modules
from mediflow.config import Config
from mediflow.models import Patient, Medicine, ConflictDetection, DrugInteraction, SeverityLevel
from mediflow.parser import DocumentParser
from mediflow.detector import ConflictDetector

# New modules
from mediflow.timeline import (
    build_patient_timeline,
    get_timeline_summary,
    get_medicine_history,
    get_upcoming_follow_ups,
)
from mediflow.specialist import (
    analyze_and_recommend_specialists,
    get_specialist_summary,
    get_critical_specialists,
    get_specialist_for_medicine,
)
from mediflow.location import (
    find_nearby_facilities,
    find_pharmacies,
    find_hospitals,
    find_diagnostic_labs,
    find_facilities_by_specialty,
    find_24h_pharmacies,
    get_facility_summary,
)

__all__ = [
    # Config
    "Config",
    
    # Models
    "Patient",
    "Medicine",
    "ConflictDetection",
    "DrugInteraction",
    "SeverityLevel",
    
    # Core modules
    "DocumentParser",
    "ConflictDetector",
    
    # Timeline
    "build_patient_timeline",
    "get_timeline_summary",
    "get_medicine_history",
    "get_upcoming_follow_ups",
    
    # Specialists
    "analyze_and_recommend_specialists",
    "get_specialist_summary",
    "get_critical_specialists",
    "get_specialist_for_medicine",
    
    # Locations
    "find_nearby_facilities",
    "find_pharmacies",
    "find_hospitals",
    "find_diagnostic_labs",
    "find_facilities_by_specialty",
    "find_24h_pharmacies",
    "get_facility_summary",
]
