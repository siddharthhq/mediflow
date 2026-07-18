"""
Specialist module - Analyzes medicines and recommends specialists with urgency levels
"""

import logging
from typing import List, Dict, Optional
from enum import Enum
import json

logger = logging.getLogger(__name__)


class UrgencyLevel(Enum):
    """Urgency levels for specialist consultation"""
    ROUTINE = "routine"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


# Mapping of medicines to specialists
MEDICINE_SPECIALIST_MAP = {
    # Cardiac medications
    "aspirin": {"specialty": "Cardiology", "urgency": "routine"},
    "warfarin": {"specialty": "Cardiology", "urgency": "routine"},
    "apixaban": {"specialty": "Cardiology", "urgency": "routine"},
    "rivaroxaban": {"specialty": "Cardiology", "urgency": "routine"},
    "lisinopril": {"specialty": "Cardiology", "urgency": "routine"},
    "enalapril": {"specialty": "Cardiology", "urgency": "routine"},
    "metoprolol": {"specialty": "Cardiology", "urgency": "routine"},
    "atenolol": {"specialty": "Cardiology", "urgency": "routine"},
    "amlodipine": {"specialty": "Cardiology", "urgency": "routine"},
    
    # Cholesterol management
    "simvastatin": {"specialty": "Cardiology/Internal Medicine", "urgency": "moderate"},
    "atorvastatin": {"specialty": "Cardiology/Internal Medicine", "urgency": "moderate"},
    "lovastatin": {"specialty": "Cardiology/Internal Medicine", "urgency": "moderate"},
    
    # Diabetes management
    "metformin": {"specialty": "Endocrinology", "urgency": "routine"},
    "insulin": {"specialty": "Endocrinology", "urgency": "high"},
    "glipizide": {"specialty": "Endocrinology", "urgency": "moderate"},
    "glyburide": {"specialty": "Endocrinology", "urgency": "moderate"},
    
    # Antibiotics
    "amoxicillin": {"specialty": "Infectious Disease", "urgency": "moderate"},
    "clarithromycin": {"specialty": "Infectious Disease", "urgency": "moderate"},
    "ciprofloxacin": {"specialty": "Infectious Disease", "urgency": "moderate"},
    "fluconazole": {"specialty": "Infectious Disease", "urgency": "moderate"},
    
    # Pain management
    "ibuprofen": {"specialty": "Rheumatology", "urgency": "routine"},
    "naproxen": {"specialty": "Rheumatology", "urgency": "routine"},
    "morphine": {"specialty": "Pain Management/Oncology", "urgency": "high"},
    "oxycodone": {"specialty": "Pain Management/Oncology", "urgency": "high"},
    
    # Mental health
    "diazepam": {"specialty": "Psychiatry", "urgency": "moderate"},
    "alprazolam": {"specialty": "Psychiatry", "urgency": "moderate"},
    "lorazepam": {"specialty": "Psychiatry", "urgency": "moderate"},
    "sertraline": {"specialty": "Psychiatry", "urgency": "moderate"},
    "fluoxetine": {"specialty": "Psychiatry", "urgency": "moderate"},
    
    # Thyroid
    "levothyroxine": {"specialty": "Endocrinology", "urgency": "routine"},
    
    # Respiratory
    "albuterol": {"specialty": "Pulmonology", "urgency": "moderate"},
    "fluticasone": {"specialty": "Pulmonology", "urgency": "moderate"},
    
    # GI
    "omeprazole": {"specialty": "Gastroenterology", "urgency": "routine"},
    "ranitidine": {"specialty": "Gastroenterology", "urgency": "routine"},
}


def normalize_medicine_name(medicine_name: str) -> str:
    """Normalize medicine name for lookup"""
    return medicine_name.lower().strip()


def get_specialist_for_medicine(medicine_name: str) -> Optional[Dict]:
    """
    Get specialist recommendation for a medicine
    
    Args:
        medicine_name: Name of the medicine
    
    Returns:
        Dictionary with specialty and urgency, or None
    """
    normalized = normalize_medicine_name(medicine_name)
    
    # Exact match
    if normalized in MEDICINE_SPECIALIST_MAP:
        return MEDICINE_SPECIALIST_MAP[normalized]
    
    # Partial match (for extended names like "Aspirin 81mg")
    for med_key, specialist_info in MEDICINE_SPECIALIST_MAP.items():
        if med_key in normalized or normalized in med_key:
            return specialist_info
    
    logger.warning(f"No specialist mapping found for: {medicine_name}")
    return None


def analyze_and_recommend_specialists(medicines_json: List[Dict]) -> Dict:
    """
    Analyze medicines and recommend specialists with urgency levels
    
    Args:
        medicines_json: List of medicine dictionaries from parser.py
    
    Returns:
        Dictionary with recommended specialists and urgency breakdown
    """
    specialists = {}
    urgency_count = {
        "routine": 0,
        "moderate": 0,
        "high": 0,
        "critical": 0,
    }
    medicines_analyzed = []
    
    for medicine in medicines_json:
        try:
            medicine_name = medicine.get("medicine_name") or medicine.get("name")
            
            if not medicine_name:
                logger.warning("Medicine missing name")
                continue
            
            specialist_info = get_specialist_for_medicine(medicine_name)
            
            if specialist_info:
                specialty = specialist_info.get("specialty", "General Medicine")
                urgency = specialist_info.get("urgency", "routine")
                
                # Add or update specialist
                if specialty not in specialists:
                    specialists[specialty] = {
                        "specialty": specialty,
                        "medicines": [],
                        "urgency": urgency,
                    }
                
                # Update urgency to highest if multiple medicines
                if urgency == "critical" or specialists[specialty]["urgency"] == "routine":
                    specialists[specialty]["urgency"] = urgency
                
                # Add medicine to specialist
                specialists[specialty]["medicines"].append(medicine_name)
                
                # Count urgency
                urgency_count[urgency] += 1
                
                medicines_analyzed.append({
                    "medicine": medicine_name,
                    "specialty": specialty,
                    "urgency": urgency,
                })
                
                logger.info(f"Recommended {specialty} for {medicine_name}")
            else:
                # No mapping found, default to General Medicine
                if "General Medicine" not in specialists:
                    specialists["General Medicine"] = {
                        "specialty": "General Medicine",
                        "medicines": [],
                        "urgency": "routine",
                    }
                specialists["General Medicine"]["medicines"].append(medicine_name)
                urgency_count["routine"] += 1
        
        except Exception as e:
            logger.error(f"Error analyzing medicine: {str(e)}")
            continue
    
    # Sort specialists by urgency (critical first)
    urgency_order = {"critical": 0, "high": 1, "moderate": 2, "routine": 3}
    sorted_specialists = sorted(
        specialists.values(),
        key=lambda x: urgency_order.get(x["urgency"], 4)
    )
    
    return {
        "recommended_specialists": sorted_specialists,
        "urgency_breakdown": urgency_count,
        "medicines_analyzed": medicines_analyzed,
        "total_specialists": len(specialists),
        "total_medicines": len(medicines_analyzed),
    }


def get_specialist_summary(recommendations: Dict) -> str:
    """
    Get human-readable summary of specialist recommendations
    
    Args:
        recommendations: Dictionary from analyze_and_recommend_specialists
    
    Returns:
        Formatted summary string
    """
    specialists = recommendations.get("recommended_specialists", [])
    urgency = recommendations.get("urgency_breakdown", {})
    total = recommendations.get("total_medicines", 0)
    
    summary = f"Specialist Recommendations ({total} medicines)\n"
    summary += "=" * 50 + "\n\n"
    
    # Urgency summary
    summary += "Urgency Breakdown:\n"
    summary += f"  🔴 Critical: {urgency.get('critical', 0)}\n"
    summary += f"  🟠 High: {urgency.get('high', 0)}\n"
    summary += f"  🟡 Moderate: {urgency.get('moderate', 0)}\n"
    summary += f"  🟢 Routine: {urgency.get('routine', 0)}\n\n"
    
    # Specialists
    summary += "Recommended Specialists:\n"
    summary += "-" * 50 + "\n\n"
    
    for specialist in specialists:
        specialty = specialist.get("specialty", "Unknown")
        medicines = specialist.get("medicines", [])
        urgency_level = specialist.get("urgency", "routine").upper()
        
        urgency_emoji = {
            "CRITICAL": "🔴",
            "HIGH": "🟠",
            "MODERATE": "🟡",
            "ROUTINE": "🟢",
        }
        emoji = urgency_emoji.get(urgency_level, "⚪")
        
        summary += f"{emoji} {specialty} ({urgency_level})\n"
        summary += f"   Medicines: {', '.join(medicines)}\n\n"
    
    return summary


def get_critical_specialists(recommendations: Dict) -> List[Dict]:
    """Get only critical and high urgency specialists"""
    specialists = recommendations.get("recommended_specialists", [])
    return [s for s in specialists if s.get("urgency") in ["critical", "high"]]


def get_specialist_by_medicine(medicine_name: str) -> Optional[Dict]:
    """
    Get specialist for a specific medicine
    
    Args:
        medicine_name: Name of the medicine
    
    Returns:
        Dictionary with specialty and urgency
    """
    return get_specialist_for_medicine(medicine_name)


def get_all_specialists_for_medicines(medicines_json: List[Dict]) -> List[str]:
    """Get unique list of all specialists needed"""
    recommendations = analyze_and_recommend_specialists(medicines_json)
    specialists = recommendations.get("recommended_specialists", [])
    return [s.get("specialty") for s in specialists]
