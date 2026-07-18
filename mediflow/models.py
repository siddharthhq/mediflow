"""
Data models for MediFlow application
"""

from dataclasses import dataclass, field, asdict
from typing import Optional, List
from datetime import datetime
from enum import Enum
import json


class SeverityLevel(Enum):
    """Severity levels for drug interactions"""
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Medicine:
    """Medicine/Drug data model"""
    name: str
    dosage: str
    frequency: str
    doctor: str
    date: str
    route: Optional[str] = None
    duration: Optional[str] = None
    side_effects: Optional[List[str]] = field(default_factory=list)
    notes: Optional[str] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return asdict(self)
    
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), indent=2)
    
    @classmethod
    def from_dict(cls, data: dict) -> "Medicine":
        """Create instance from dictionary"""
        return cls(
            name=data.get("name", ""),
            dosage=data.get("dosage", ""),
            frequency=data.get("frequency", ""),
            doctor=data.get("doctor", ""),
            date=data.get("date", ""),
            route=data.get("route"),
            duration=data.get("duration"),
            side_effects=data.get("side_effects", []),
            notes=data.get("notes"),
        )


@dataclass
class Patient:
    """Patient data model"""
    patient_id: str
    name: str
    age: Optional[int] = None
    gender: Optional[str] = None
    allergies: List[str] = field(default_factory=list)
    medical_conditions: List[str] = field(default_factory=list)
    medications: List[Medicine] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def add_medicine(self, medicine: Medicine) -> None:
        """Add a medicine to patient's medications"""
        self.medications.append(medicine)
        self.updated_at = datetime.now().isoformat()
    
    def remove_medicine(self, medicine_name: str) -> bool:
        """Remove a medicine by name"""
        initial_length = len(self.medications)
        self.medications = [
            m for m in self.medications if m.name.lower() != medicine_name.lower()
        ]
        if len(self.medications) < initial_length:
            self.updated_at = datetime.now().isoformat()
            return True
        return False
    
    def get_active_medicines(self) -> List[Medicine]:
        """Get all active medicines for this patient"""
        return self.medications
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        data = asdict(self)
        data["medications"] = [m.to_dict() for m in self.medications]
        return data
    
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), indent=2, default=str)
    
    @classmethod
    def from_dict(cls, data: dict) -> "Patient":
        """Create instance from dictionary"""
        medicines = [
            Medicine.from_dict(m) for m in data.get("medications", [])
        ]
        return cls(
            patient_id=data.get("patient_id", ""),
            name=data.get("name", ""),
            age=data.get("age"),
            gender=data.get("gender"),
            allergies=data.get("allergies", []),
            medical_conditions=data.get("medical_conditions", []),
            medications=medicines,
            created_at=data.get("created_at", datetime.now().isoformat()),
            updated_at=data.get("updated_at", datetime.now().isoformat()),
        )


@dataclass
class DrugInteraction:
    """Individual drug interaction details"""
    drug1: str
    drug2: str
    interaction_type: str
    description: str
    severity: SeverityLevel
    recommendation: str
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "drug1": self.drug1,
            "drug2": self.drug2,
            "interaction_type": self.interaction_type,
            "description": self.description,
            "severity": self.severity.value,
            "recommendation": self.recommendation,
        }


@dataclass
class ConflictDetection:
    """Conflict detection result"""
    patient_id: str
    analyzed_at: str = field(default_factory=lambda: datetime.now().isoformat())
    has_conflicts: bool = False
    interactions: List[DrugInteraction] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    risk_score: float = 0.0  # 0.0 to 1.0
    
    def add_interaction(self, interaction: DrugInteraction) -> None:
        """Add a drug interaction"""
        self.interactions.append(interaction)
        self.has_conflicts = True
        self._update_risk_score()
    
    def add_warning(self, warning: str) -> None:
        """Add a warning message"""
        self.warnings.append(warning)
    
    def _update_risk_score(self) -> None:
        """Update risk score based on interactions"""
        if not self.interactions:
            self.risk_score = 0.0
            return
        
        severity_weights = {
            SeverityLevel.CRITICAL: 1.0,
            SeverityLevel.HIGH: 0.75,
            SeverityLevel.MODERATE: 0.5,
            SeverityLevel.LOW: 0.25,
        }
        
        total_weight = sum(
            severity_weights.get(i.severity, 0) for i in self.interactions
        )
        self.risk_score = min(total_weight / len(self.interactions), 1.0)
    
    def get_severity_breakdown(self) -> dict:
        """Get breakdown of interactions by severity"""
        breakdown = {
            "critical": 0,
            "high": 0,
            "moderate": 0,
            "low": 0,
        }
        for interaction in self.interactions:
            breakdown[interaction.severity.value] += 1
        return breakdown
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "patient_id": self.patient_id,
            "analyzed_at": self.analyzed_at,
            "has_conflicts": self.has_conflicts,
            "risk_score": round(self.risk_score, 3),
            "severity_breakdown": self.get_severity_breakdown(),
            "interactions": [i.to_dict() for i in self.interactions],
            "warnings": self.warnings,
        }
    
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), indent=2)
