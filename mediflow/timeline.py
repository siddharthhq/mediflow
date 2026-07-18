"""
Timeline module - Creates chronological patient medication and consultation timeline
"""

import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
import json

logger = logging.getLogger(__name__)


@dataclass
class TimelineEvent:
    """Individual timeline event"""
    date: str
    event_type: str
    details: Dict[str, Any]
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "date": self.date,
            "type": self.event_type,
            **self.details
        }


class PatientTimeline:
    """Manages patient medication and consultation timeline"""
    
    def __init__(self):
        """Initialize timeline manager"""
        self.events: List[TimelineEvent] = []
    
    def add_event(self, event: TimelineEvent) -> None:
        """Add event to timeline"""
        self.events.append(event)
    
    def add_medicine_event(
        self,
        date: str,
        medicine: str,
        dosage: str,
        frequency: str,
        doctor: str,
        duration_days: Optional[int] = None,
    ) -> None:
        """Add medicine prescription event"""
        details = {
            "medicine": medicine,
            "dosage": dosage,
            "frequency": frequency,
            "doctor": doctor,
        }
        
        if duration_days:
            try:
                start_date = datetime.strptime(date, "%Y-%m-%d")
                end_date = start_date + timedelta(days=duration_days)
                details["duration_days"] = duration_days
                details["end_date"] = end_date.strftime("%Y-%m-%d")
            except ValueError as e:
                logger.warning(f"Invalid date format: {e}")
        
        event = TimelineEvent(
            date=date,
            event_type="medicine_prescribed",
            details=details
        )
        self.add_event(event)
    
    def add_consultation_event(
        self,
        date: str,
        doctor: str,
        specialty: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> None:
        """Add consultation event"""
        details = {"doctor": doctor}
        
        if specialty:
            details["specialty"] = specialty
        if notes:
            details["notes"] = notes
        
        event = TimelineEvent(
            date=date,
            event_type="consultation",
            details=details
        )
        self.add_event(event)
    
    def add_follow_up_event(
        self,
        date: str,
        action: str = "Prescription refill needed or follow-up consultation",
    ) -> None:
        """Add follow-up due event"""
        details = {"action": action}
        event = TimelineEvent(
            date=date,
            event_type="follow_up_due",
            details=details
        )
        self.add_event(event)
    
    def sort_by_date(self) -> None:
        """Sort timeline events by date"""
        self.events.sort(key=lambda e: datetime.strptime(e.date, "%Y-%m-%d"))
    
    def get_timeline(self) -> List[Dict]:
        """Get sorted timeline as list of dictionaries"""
        self.sort_by_date()
        return [event.to_dict() for event in self.events]
    
    def to_dict(self) -> dict:
        """Convert timeline to dictionary"""
        return {"timeline": self.get_timeline()}
    
    def to_json(self) -> str:
        """Convert timeline to JSON string"""
        return json.dumps(self.to_dict(), indent=2)


def parse_date(date_string: str) -> Optional[datetime]:
    """Parse date string in multiple formats"""
    if not date_string:
        return None
    
    formats = [
        "%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d",
        "%B %d, %Y", "%b %d, %Y", "%d %B %Y", "%d %b %Y",
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_string.strip(), fmt)
        except ValueError:
            continue
    
    logger.warning(f"Could not parse date: {date_string}")
    return None


def normalize_date(date_string: str, target_format: str = "%Y-%m-%d") -> str:
    """Normalize date string to target format"""
    parsed = parse_date(date_string)
    if parsed:
        return parsed.strftime(target_format)
    return date_string


def extract_duration_days(duration_string: Optional[str]) -> Optional[int]:
    """Extract duration in days from string"""
    if not duration_string:
        return None
    
    duration_lower = duration_string.lower().strip()
    parts = duration_lower.split()
    
    if len(parts) < 2:
        return None
    
    try:
        number = int(parts[0])
    except ValueError:
        logger.warning(f"Could not extract number from duration: {duration_string}")
        return None
    
    unit = parts[1]
    conversions = {
        "day": 1, "days": 1, "week": 7, "weeks": 7,
        "month": 30, "months": 30, "year": 365, "years": 365,
    }
    
    multiplier = conversions.get(unit)
    if multiplier:
        return number * multiplier
    
    logger.warning(f"Unknown duration unit: {unit}")
    return None


def build_patient_timeline(
    medicines_json: List[Dict],
    consultations_list: Optional[List[Dict]] = None,
) -> Dict:
    """
    Build chronological patient timeline from medicines and consultations
    
    Args:
        medicines_json: List of medicine dictionaries
        consultations_list: Optional list of consultation records
    
    Returns:
        Dictionary with "timeline" key containing sorted events
    """
    timeline = PatientTimeline()
    
    if consultations_list:
        for consultation in consultations_list:
            try:
                date = consultation.get("date")
                doctor = consultation.get("doctor")
                specialty = consultation.get("specialty")
                notes = consultation.get("notes")
                
                if not date or not doctor:
                    logger.warning("Consultation missing date or doctor")
                    continue
                
                normalized_date = normalize_date(date)
                timeline.add_consultation_event(
                    date=normalized_date,
                    doctor=doctor,
                    specialty=specialty,
                    notes=notes,
                )
                logger.info(f"Added consultation: {doctor} on {normalized_date}")
            except Exception as e:
                logger.error(f"Error processing consultation: {str(e)}")
                continue
    
    for medicine in medicines_json:
        try:
            medicine_name = medicine.get("medicine_name") or medicine.get("name")
            dosage = medicine.get("dosage")
            frequency = medicine.get("frequency")
            doctor = medicine.get("doctor")
            date = medicine.get("date")
            
            if not all([medicine_name, dosage, frequency, doctor, date]):
                logger.warning(f"Medicine missing required fields: {medicine_name}")
                continue
            
            normalized_date = normalize_date(date)
            duration_str = medicine.get("duration")
            duration_days = extract_duration_days(duration_str) if duration_str else None
            
            timeline.add_medicine_event(
                date=normalized_date,
                medicine=medicine_name,
                dosage=dosage,
                frequency=frequency,
                doctor=doctor,
                duration_days=duration_days,
            )
            logger.info(f"Added medicine: {medicine_name} on {normalized_date}")
            
            if duration_days:
                follow_up_date = (
                    datetime.strptime(normalized_date, "%Y-%m-%d")
                    + timedelta(days=duration_days)
                ).strftime("%Y-%m-%d")
                
                timeline.add_follow_up_event(
                    date=follow_up_date,
                    action=f"Refill/follow-up for {medicine_name}",
                )
        except Exception as e:
            logger.error(f"Error processing medicine: {str(e)}")
            continue
    
    timeline.sort_by_date()
    result = timeline.to_dict()
    logger.info(f"Timeline created with {len(result['timeline'])} events")
    return result


def get_timeline_summary(timeline_dict: Dict) -> str:
    """Get human-readable summary of timeline"""
    events = timeline_dict.get("timeline", [])
    
    if not events:
        return "No timeline events"
    
    summary = f"Patient Timeline ({len(events)} events)\n"
    summary += "=" * 50 + "\n\n"
    
    for event in events:
        date = event.get("date", "Unknown")
        event_type = event.get("type", "unknown")
        
        if event_type == "consultation":
            doctor = event.get("doctor", "Unknown")
            specialty = event.get("specialty", "")
            summary += f"📅 {date} - 👨‍⚕️ CONSULTATION\n   Doctor: {doctor}\n"
            if specialty:
                summary += f"   Specialty: {specialty}\n"
        
        elif event_type == "medicine_prescribed":
            medicine = event.get("medicine", "Unknown")
            dosage = event.get("dosage", "")
            frequency = event.get("frequency", "")
            end_date = event.get("end_date", "")
            summary += f"📅 {date} - 💊 MEDICINE\n   {medicine} {dosage} - {frequency}\n"
            if end_date:
                summary += f"   Until: {end_date}\n"
        
        elif event_type == "follow_up_due":
            action = event.get("action", "Follow-up")
            summary += f"📅 {date} - ⏰ FOLLOW-UP\n   {action}\n"
        
        summary += "\n"
    
    return summary


def get_medicine_history(timeline_dict: Dict) -> List[Dict]:
    """Extract medicine prescription history"""
    events = timeline_dict.get("timeline", [])
    return [e for e in events if e.get("type") == "medicine_prescribed"]


def get_upcoming_follow_ups(timeline_dict: Dict) -> List[Dict]:
    """Extract upcoming follow-ups"""
    events = timeline_dict.get("timeline", [])
    today = datetime.now().strftime("%Y-%m-%d")
    return [e for e in events if e.get("type") == "follow_up_due" and e.get("date") >= today]
