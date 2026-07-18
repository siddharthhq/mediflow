"""
Conflict Detection module - Detects dangerous drug interactions and conflicts
"""

import logging
from typing import List, Dict, Tuple
from mediflow.models import Medicine, ConflictDetection, DrugInteraction, SeverityLevel

logger = logging.getLogger(__name__)


class ConflictDetector:
    """
    Detects dangerous drug interactions and combinations
    """
    
    # Drug interaction database
    DRUG_INTERACTIONS: Dict[str, List[Dict]] = {
        # NSAIDs interactions
        "ibuprofen": [
            {
                "with": "aspirin",
                "type": "Duplication of Effect",
                "severity": "critical",
                "description": "Combined NSAIDs increase risk of GI bleeding and ulcers",
                "recommendation": "Use only one NSAID; consider alternatives like acetaminophen",
            },
            {
                "with": "warfarin",
                "type": "Interaction",
                "severity": "high",
                "description": "NSAIDs increase bleeding risk when combined with anticoagulants",
                "recommendation": "Monitor INR closely; consider alternative pain relief",
            },
            {
                "with": "methotrexate",
                "type": "Interaction",
                "severity": "high",
                "description": "NSAIDs can increase methotrexate toxicity",
                "recommendation": "Use alternative pain relief; monitor renal function",
            },
        ],
        "naproxen": [
            {
                "with": "aspirin",
                "type": "Duplication of Effect",
                "severity": "critical",
                "description": "Combined NSAIDs increase risk of GI bleeding",
                "recommendation": "Use only one NSAID",
            },
            {
                "with": "warfarin",
                "type": "Interaction",
                "severity": "high",
                "description": "Increases bleeding risk",
                "recommendation": "Monitor INR; avoid combination if possible",
            },
        ],
        "aspirin": [
            {
                "with": "warfarin",
                "type": "Interaction",
                "severity": "high",
                "description": "Combined anticoagulants increase bleeding risk",
                "recommendation": "Use only if specifically indicated; close monitoring required",
            },
            {
                "with": "ibuprofen",
                "type": "Duplication of Effect",
                "severity": "critical",
                "description": "Combined NSAIDs increase GI bleeding risk",
                "recommendation": "Use only one NSAID",
            },
        ],
        
        # Anticoagulants
        "warfarin": [
            {
                "with": "aspirin",
                "type": "Interaction",
                "severity": "high",
                "description": "Increases bleeding risk",
                "recommendation": "Close INR monitoring; consider alternatives",
            },
            {
                "with": "ibuprofen",
                "type": "Interaction",
                "severity": "high",
                "description": "NSAIDs increase bleeding risk",
                "recommendation": "Avoid; use acetaminophen instead",
            },
            {
                "with": "fluconazole",
                "type": "Interaction",
                "severity": "high",
                "description": "Increases warfarin effect; higher bleeding risk",
                "recommendation": "Monitor INR more frequently; may need dose adjustment",
            },
        ],
        "apixaban": [
            {
                "with": "ibuprofen",
                "type": "Interaction",
                "severity": "high",
                "description": "Increases bleeding risk",
                "recommendation": "Avoid NSAIDs; use acetaminophen",
            },
        ],
        "rivaroxaban": [
            {
                "with": "aspirin",
                "type": "Interaction",
                "severity": "high",
                "description": "Increases bleeding risk",
                "recommendation": "Use only if clearly indicated",
            },
        ],
        
        # Statins
        "simvastatin": [
            {
                "with": "fluconazole",
                "type": "Interaction",
                "severity": "high",
                "description": "Increases statin levels; risk of myopathy",
                "recommendation": "Monitor for muscle pain; consider alternative statin",
            },
            {
                "with": "clarithromycin",
                "type": "Interaction",
                "severity": "high",
                "description": "Increases statin levels; rhabdomyolysis risk",
                "recommendation": "Use alternative antibiotic or statin",
            },
        ],
        "atorvastatin": [
            {
                "with": "clarithromycin",
                "type": "Interaction",
                "severity": "moderate",
                "description": "May increase statin levels",
                "recommendation": "Monitor muscle symptoms; safe at lower doses",
            },
        ],
        
        # Antibiotics
        "fluconazole": [
            {
                "with": "warfarin",
                "type": "Interaction",
                "severity": "high",
                "description": "Increases anticoagulant effect",
                "recommendation": "Monitor INR closely",
            },
            {
                "with": "simvastatin",
                "type": "Interaction",
                "severity": "high",
                "description": "Increases statin levels",
                "recommendation": "Consider alternative agents",
            },
        ],
        "clarithromycin": [
            {
                "with": "simvastatin",
                "type": "Interaction",
                "severity": "high",
                "description": "Risk of rhabdomyolysis",
                "recommendation": "Use alternative antibiotic",
            },
        ],
        
        # ACE Inhibitors and related
        "lisinopril": [
            {
                "with": "potassium",
                "type": "Interaction",
                "severity": "high",
                "description": "Risk of hyperkalemia",
                "recommendation": "Monitor potassium levels",
            },
        ],
        "enalapril": [
            {
                "with": "potassium",
                "type": "Interaction",
                "severity": "high",
                "description": "Risk of hyperkalemia",
                "recommendation": "Monitor potassium levels",
            },
        ],
        
        # Opioids
        "morphine": [
            {
                "with": "benzodiazepine",
                "type": "Interaction",
                "severity": "critical",
                "description": "Risk of respiratory depression and overdose",
                "recommendation": "Avoid combination; if necessary, use lower doses and monitor closely",
            },
        ],
        "oxycodone": [
            {
                "with": "benzodiazepine",
                "type": "Interaction",
                "severity": "critical",
                "description": "Risk of respiratory depression",
                "recommendation": "Avoid combination",
            },
        ],
        
        # Benzodiazepines
        "diazepam": [
            {
                "with": "morphine",
                "type": "Interaction",
                "severity": "critical",
                "description": "Risk of respiratory depression",
                "recommendation": "Avoid; use alternative treatments",
            },
        ],
        "alprazolam": [
            {
                "with": "oxycodone",
                "type": "Interaction",
                "severity": "critical",
                "description": "Risk of respiratory depression",
                "recommendation": "Avoid combination",
            },
        ],
        
        # Antibiotics - Fluoroquinolones
        "ciprofloxacin": [
            {
                "with": "tizanidine",
                "type": "Interaction",
                "severity": "high",
                "description": "Increases tizanidine levels",
                "recommendation": "Avoid combination",
            },
        ],
    }
    
    def __init__(self):
        """Initialize ConflictDetector"""
        self.interaction_database = self.DRUG_INTERACTIONS
    
    def detect_conflicts(
        self, medicines: List[Medicine], patient_id: str = "unknown"
    ) -> ConflictDetection:
        """
        Detect drug interactions in a list of medicines
        
        Args:
            medicines: List of Medicine objects
            patient_id: Patient identifier
            
        Returns:
            ConflictDetection object with detected interactions
        """
        conflicts = ConflictDetection(patient_id=patient_id)
        
        if len(medicines) < 2:
            logger.info("Less than 2 medicines; no interactions to check")
            return conflicts
        
        # Check all pairs of medicines
        for i in range(len(medicines)):
            for j in range(i + 1, len(medicines)):
                medicine1 = medicines[i]
                medicine2 = medicines[j]
                
                interactions = self._check_interaction_pair(medicine1, medicine2)
                
                for interaction in interactions:
                    conflicts.add_interaction(interaction)
                    logger.warning(
                        f"Found {interaction.severity.value} interaction: "
                        f"{interaction.drug1} + {interaction.drug2}"
                    )
        
        # Add warnings for high-risk medicines
        self._add_medicine_warnings(medicines, conflicts)
        
        logger.info(
            f"Conflict detection complete: {len(conflicts.interactions)} "
            f"interaction(s) found, risk score: {conflicts.risk_score:.2f}"
        )
        
        return conflicts
    
    def _check_interaction_pair(
        self, medicine1: Medicine, medicine2: Medicine
    ) -> List[DrugInteraction]:
        """
        Check interaction between two medicines
        
        Args:
            medicine1: First medicine
            medicine2: Second medicine
            
        Returns:
            List of DrugInteraction objects
        """
        interactions = []
        
        # Normalize medicine names for comparison
        drug1_name = self._normalize_drug_name(medicine1.name)
        drug2_name = self._normalize_drug_name(medicine2.name)
        
        # Check if drug1 has interactions with drug2
        if drug1_name in self.interaction_database:
            for interaction_info in self.interaction_database[drug1_name]:
                if self._matches_drug(interaction_info["with"], drug2_name):
                    interactions.append(
                        DrugInteraction(
                            drug1=medicine1.name,
                            drug2=medicine2.name,
                            interaction_type=interaction_info["type"],
                            description=interaction_info["description"],
                            severity=SeverityLevel(interaction_info["severity"]),
                            recommendation=interaction_info["recommendation"],
                        )
                    )
        
        # Check if drug2 has interactions with drug1
        if drug2_name in self.interaction_database:
            for interaction_info in self.interaction_database[drug2_name]:
                if self._matches_drug(interaction_info["with"], drug1_name):
                    # Check if we already added this (to avoid duplicates)
                    if not any(
                        i.drug1 == medicine2.name and i.drug2 == medicine1.name
                        for i in interactions
                    ):
                        interactions.append(
                            DrugInteraction(
                                drug1=medicine2.name,
                                drug2=medicine1.name,
                                interaction_type=interaction_info["type"],
                                description=interaction_info["description"],
                                severity=SeverityLevel(interaction_info["severity"]),
                                recommendation=interaction_info["recommendation"],
                            )
                        )
        
        return interactions
    
    def _normalize_drug_name(self, name: str) -> str:
        """
        Normalize drug name for comparison
        
        Args:
            name: Drug name
            
        Returns:
            Normalized name
        """
        # Convert to lowercase, remove brand name markers, common words
        normalized = name.lower().strip()
        
        # Remove common suffixes
        suffixes = ["xl", "er", "ir", "sr", "cr", "hcl", "sodium"]
        for suffix in suffixes:
            if normalized.endswith(suffix):
                normalized = normalized[: -len(suffix)].strip()
        
        return normalized
    
    def _matches_drug(self, target: str, drug_name: str) -> bool:
        """
        Check if drug matches target (handles generic and brand names)
        
        Args:
            target: Target drug name from database
            drug_name: Drug name to check
            
        Returns:
            True if match
        """
        target_normalized = self._normalize_drug_name(target)
        
        # Exact match or substring match (for broader matches like "benzodiazepine")
        if target_normalized == drug_name:
            return True
        
        # Handle drug classes
        drug_classes = {
            "nsaid": ["ibuprofen", "naproxen", "aspirin", "ketoprofen", "indomethacin"],
            "benzodiazepine": ["diazepam", "alprazolam", "lorazepam", "clonazepam", "midazolam"],
            "potassium": ["potassium", "kcl", "potassium chloride"],
            "statin": ["simvastatin", "atorvastatin", "lovastatin", "pravastatin"],
        }
        
        for class_name, drugs in drug_classes.items():
            if target_normalized == class_name:
                if any(self._normalize_drug_name(d) == drug_name for d in drugs):
                    return True
        
        return False
    
    def _add_medicine_warnings(
        self, medicines: List[Medicine], conflicts: ConflictDetection
    ) -> None:
        """
        Add warnings for high-risk medicines
        
        Args:
            medicines: List of medicines
            conflicts: ConflictDetection object to update
        """
        high_risk_classes = {
            "opioid": ["morphine", "oxycodone", "hydrocodone", "codeine"],
            "anticoagulant": ["warfarin", "apixaban", "rivaroxaban", "dabigatran"],
        }
        
        for medicine in medicines:
            drug_name = self._normalize_drug_name(medicine.name)
            
            for risk_class, drugs in high_risk_classes.items():
                if any(self._normalize_drug_name(d) == drug_name for d in drugs):
                    conflicts.add_warning(
                        f"Patient is on {risk_class}: {medicine.name}. "
                        f"Requires careful monitoring and dose adjustment."
                    )
    
    def get_interaction_summary(self, conflicts: ConflictDetection) -> str:
        """
        Get human-readable summary of conflicts
        
        Args:
            conflicts: ConflictDetection object
            
        Returns:
            Formatted summary string
        """
        if not conflicts.has_conflicts:
            return "✓ No drug interactions detected"
        
        summary = f"⚠ {len(conflicts.interactions)} interaction(s) detected\n"
        summary += f"Risk Score: {conflicts.risk_score:.1%}\n\n"
        
        # Group by severity
        by_severity = {}
        for interaction in conflicts.interactions:
            severity = interaction.severity.value
            if severity not in by_severity:
                by_severity[severity] = []
            by_severity[severity].append(interaction)
        
        # Display by severity level
        severity_order = ["critical", "high", "moderate", "low"]
        for severity in severity_order:
            if severity in by_severity:
                interactions = by_severity[severity]
                summary += f"\n{severity.upper()} ({len(interactions)}):\n"
                for interaction in interactions:
                    summary += (
                        f"  • {interaction.drug1} + {interaction.drug2}\n"
                        f"    {interaction.description}\n"
                        f"    → {interaction.recommendation}\n"
                    )
        
        if conflicts.warnings:
            summary += f"\nWARNINGS:\n"
            for warning in conflicts.warnings:
                summary += f"  • {warning}\n"
        
        return summary
