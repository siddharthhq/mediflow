"""
Unit tests for MediFlow components
Run with: python -m pytest test_mediflow.py -v
"""

import json
from mediflow.models import Medicine, Patient, ConflictDetection, DrugInteraction, SeverityLevel
from mediflow.detector import ConflictDetector


class TestMedicine:
    """Test Medicine model"""
    
    def test_medicine_creation(self):
        """Test creating a medicine"""
        med = Medicine(
            name="Amoxicillin",
            dosage="500mg",
            frequency="Three times daily",
            doctor="Dr. Smith",
            date="2024-01-15"
        )
        
        assert med.name == "Amoxicillin"
        assert med.dosage == "500mg"
        assert med.frequency == "Three times daily"
        assert med.doctor == "Dr. Smith"
        assert med.date == "2024-01-15"
    
    def test_medicine_to_dict(self):
        """Test medicine to dictionary conversion"""
        med = Medicine(
            name="Ibuprofen",
            dosage="400mg",
            frequency="Twice daily",
            doctor="Dr. Jones",
            date="2024-01-16"
        )
        
        data = med.to_dict()
        assert data["name"] == "Ibuprofen"
        assert data["dosage"] == "400mg"
    
    def test_medicine_to_json(self):
        """Test medicine to JSON conversion"""
        med = Medicine(
            name="Aspirin",
            dosage="81mg",
            frequency="Once daily",
            doctor="Dr. Brown",
            date="2024-01-17"
        )
        
        json_str = med.to_json()
        data = json.loads(json_str)
        assert data["name"] == "Aspirin"
    
    def test_medicine_from_dict(self):
        """Test creating medicine from dictionary"""
        data = {
            "name": "Lisinopril",
            "dosage": "10mg",
            "frequency": "Once daily",
            "doctor": "Dr. Smith",
            "date": "2024-01-15"
        }
        
        med = Medicine.from_dict(data)
        assert med.name == "Lisinopril"
        assert med.dosage == "10mg"


class TestPatient:
    """Test Patient model"""
    
    def test_patient_creation(self):
        """Test creating a patient"""
        patient = Patient(
            patient_id="P001",
            name="Jane Doe",
            age=45,
            gender="Female"
        )
        
        assert patient.patient_id == "P001"
        assert patient.name == "Jane Doe"
        assert patient.age == 45
        assert patient.gender == "Female"
    
    def test_add_medicine(self):
        """Test adding medicine to patient"""
        patient = Patient(patient_id="P001", name="John Doe")
        
        med = Medicine(
            name="Metformin",
            dosage="1000mg",
            frequency="Twice daily",
            doctor="Dr. Smith",
            date="2024-01-15"
        )
        
        patient.add_medicine(med)
        assert len(patient.medications) == 1
        assert patient.medications[0].name == "Metformin"
    
    def test_remove_medicine(self):
        """Test removing medicine from patient"""
        patient = Patient(patient_id="P001", name="Jane Doe")
        
        med1 = Medicine("Drug1", "10mg", "Daily", "Dr. Smith", "2024-01-15")
        med2 = Medicine("Drug2", "20mg", "Daily", "Dr. Jones", "2024-01-16")
        
        patient.add_medicine(med1)
        patient.add_medicine(med2)
        assert len(patient.medications) == 2
        
        removed = patient.remove_medicine("Drug1")
        assert removed is True
        assert len(patient.medications) == 1
        assert patient.medications[0].name == "Drug2"
    
    def test_get_active_medicines(self):
        """Test getting active medicines"""
        patient = Patient(patient_id="P001", name="John Doe")
        
        meds = [
            Medicine(f"Drug{i}", "10mg", "Daily", "Dr. Smith", "2024-01-15")
            for i in range(3)
        ]
        
        for med in meds:
            patient.add_medicine(med)
        
        active = patient.get_active_medicines()
        assert len(active) == 3
    
    def test_patient_to_json(self):
        """Test patient to JSON conversion"""
        patient = Patient(patient_id="P001", name="Jane Doe", age=45)
        med = Medicine("Aspirin", "81mg", "Daily", "Dr. Smith", "2024-01-15")
        patient.add_medicine(med)
        
        json_str = patient.to_json()
        data = json.loads(json_str)
        
        assert data["patient_id"] == "P001"
        assert data["name"] == "Jane Doe"
        assert len(data["medications"]) == 1


class TestConflictDetector:
    """Test ConflictDetector"""
    
    def test_no_conflicts(self):
        """Test medicines with no conflicts"""
        meds = [
            Medicine("Metformin", "1000mg", "Twice daily", "Dr. Smith", "2024-01-15"),
            Medicine("Lisinopril", "10mg", "Once daily", "Dr. Jones", "2024-01-16"),
        ]
        
        detector = ConflictDetector()
        conflicts = detector.detect_conflicts(meds)
        
        assert not conflicts.has_conflicts
        assert len(conflicts.interactions) == 0
        assert conflicts.risk_score == 0.0
    
    def test_critical_conflict(self):
        """Test detection of critical drug interaction"""
        meds = [
            Medicine("Ibuprofen", "400mg", "Twice daily", "Dr. Smith", "2024-01-15"),
            Medicine("Aspirin", "81mg", "Once daily", "Dr. Jones", "2024-01-16"),
        ]
        
        detector = ConflictDetector()
        conflicts = detector.detect_conflicts(meds)
        
        assert conflicts.has_conflicts
        assert len(conflicts.interactions) > 0
        # Should detect the NSAID + NSAID conflict
        found_critical = any(
            i.severity == SeverityLevel.CRITICAL
            for i in conflicts.interactions
        )
        assert found_critical
    
    def test_warfarin_ibuprofen_interaction(self):
        """Test warfarin + ibuprofen interaction"""
        meds = [
            Medicine("Warfarin", "5mg", "Once daily", "Dr. Smith", "2024-01-15"),
            Medicine("Ibuprofen", "400mg", "Twice daily", "Dr. Jones", "2024-01-16"),
        ]
        
        detector = ConflictDetector()
        conflicts = detector.detect_conflicts(meds)
        
        assert conflicts.has_conflicts
        assert len(conflicts.interactions) > 0
        
        # Should find high severity interaction
        high_severity = [i for i in conflicts.interactions if i.severity == SeverityLevel.HIGH]
        assert len(high_severity) > 0
    
    def test_risk_score_calculation(self):
        """Test risk score calculation"""
        meds = [
            Medicine("Warfarin", "5mg", "Once daily", "Dr. Smith", "2024-01-15"),
            Medicine("Ibuprofen", "400mg", "Twice daily", "Dr. Jones", "2024-01-16"),
            Medicine("Aspirin", "81mg", "Once daily", "Dr. Brown", "2024-01-17"),
        ]
        
        detector = ConflictDetector()
        conflicts = detector.detect_conflicts(meds)
        
        # Should have elevated risk score
        assert conflicts.risk_score > 0
        assert conflicts.risk_score <= 1.0
    
    def test_severity_breakdown(self):
        """Test severity breakdown"""
        meds = [
            Medicine("Warfarin", "5mg", "Once daily", "Dr. Smith", "2024-01-15"),
            Medicine("Ibuprofen", "400mg", "Twice daily", "Dr. Jones", "2024-01-16"),
        ]
        
        detector = ConflictDetector()
        conflicts = detector.detect_conflicts(meds)
        
        breakdown = conflicts.get_severity_breakdown()
        assert "critical" in breakdown
        assert "high" in breakdown
        assert "moderate" in breakdown
        assert "low" in breakdown
    
    def test_drug_name_normalization(self):
        """Test drug name normalization"""
        detector = ConflictDetector()
        
        # Test suffix removal
        assert detector._normalize_drug_name("Ibuprofen XL") == "ibuprofen"
        assert detector._normalize_drug_name("Simvastatin ER") == "simvastatin"
        assert detector._normalize_drug_name("Lisinopril HCL") == "lisinopril"
    
    def test_drug_class_matching(self):
        """Test drug class matching"""
        meds = [
            Medicine("Naproxen", "500mg", "Twice daily", "Dr. Smith", "2024-01-15"),
            Medicine("Aspirin", "81mg", "Once daily", "Dr. Jones", "2024-01-16"),
        ]
        
        detector = ConflictDetector()
        conflicts = detector.detect_conflicts(meds)
        
        # Both are NSAIDs, should detect conflict
        assert conflicts.has_conflicts
    
    def test_interaction_summary(self):
        """Test interaction summary generation"""
        meds = [
            Medicine("Warfarin", "5mg", "Once daily", "Dr. Smith", "2024-01-15"),
            Medicine("Ibuprofen", "400mg", "Twice daily", "Dr. Jones", "2024-01-16"),
        ]
        
        detector = ConflictDetector()
        conflicts = detector.detect_conflicts(meds)
        
        summary = detector.get_interaction_summary(conflicts)
        
        assert "interaction" in summary.lower()
        assert "warfarin" in summary.lower() or "ibuprofen" in summary.lower()
    
    def test_single_medicine(self):
        """Test with single medicine (no conflicts possible)"""
        meds = [
            Medicine("Metformin", "1000mg", "Twice daily", "Dr. Smith", "2024-01-15")
        ]
        
        detector = ConflictDetector()
        conflicts = detector.detect_conflicts(meds)
        
        assert not conflicts.has_conflicts
        assert len(conflicts.interactions) == 0
    
    def test_empty_medicine_list(self):
        """Test with empty medicine list"""
        detector = ConflictDetector()
        conflicts = detector.detect_conflicts([])
        
        assert not conflicts.has_conflicts
        assert len(conflicts.interactions) == 0


class TestDrugInteraction:
    """Test DrugInteraction model"""
    
    def test_interaction_creation(self):
        """Test creating drug interaction"""
        interaction = DrugInteraction(
            drug1="Warfarin",
            drug2="Ibuprofen",
            interaction_type="Interaction",
            description="Increases bleeding risk",
            severity=SeverityLevel.HIGH,
            recommendation="Monitor INR closely"
        )
        
        assert interaction.drug1 == "Warfarin"
        assert interaction.drug2 == "Ibuprofen"
        assert interaction.severity == SeverityLevel.HIGH
    
    def test_interaction_to_dict(self):
        """Test interaction to dict conversion"""
        interaction = DrugInteraction(
            drug1="Aspirin",
            drug2="Ibuprofen",
            interaction_type="Duplication",
            description="Both NSAIDs",
            severity=SeverityLevel.CRITICAL,
            recommendation="Use only one"
        )
        
        data = interaction.to_dict()
        assert data["drug1"] == "Aspirin"
        assert data["severity"] == "critical"


class TestConflictDetectionResult:
    """Test ConflictDetection result model"""
    
    def test_conflict_detection_creation(self):
        """Test creating conflict detection result"""
        conflicts = ConflictDetection(patient_id="P001")
        
        assert conflicts.patient_id == "P001"
        assert not conflicts.has_conflicts
        assert conflicts.risk_score == 0.0
        assert len(conflicts.interactions) == 0
    
    def test_add_interaction(self):
        """Test adding interaction to result"""
        conflicts = ConflictDetection(patient_id="P001")
        
        interaction = DrugInteraction(
            drug1="Warfarin",
            drug2="Ibuprofen",
            interaction_type="Interaction",
            description="Increases bleeding risk",
            severity=SeverityLevel.HIGH,
            recommendation="Avoid"
        )
        
        conflicts.add_interaction(interaction)
        
        assert conflicts.has_conflicts
        assert len(conflicts.interactions) == 1
        assert conflicts.risk_score > 0
    
    def test_add_warning(self):
        """Test adding warning"""
        conflicts = ConflictDetection(patient_id="P001")
        
        conflicts.add_warning("Patient is on anticoagulant")
        
        assert len(conflicts.warnings) == 1
        assert "anticoagulant" in conflicts.warnings[0]
    
    def test_conflict_to_json(self):
        """Test conflict detection to JSON"""
        conflicts = ConflictDetection(patient_id="P001")
        
        interaction = DrugInteraction(
            drug1="Aspirin",
            drug2="Ibuprofen",
            interaction_type="Duplication",
            description="NSAIDs",
            severity=SeverityLevel.CRITICAL,
            recommendation="Use one only"
        )
        conflicts.add_interaction(interaction)
        
        json_str = conflicts.to_json()
        data = json.loads(json_str)
        
        assert data["patient_id"] == "P001"
        assert data["has_conflicts"]
        assert len(data["interactions"]) == 1


def test_integration_workflow():
    """Integration test: complete workflow"""
    
    # Create patient
    patient = Patient(
        patient_id="P001",
        name="Test Patient",
        age=50,
        allergies=["Penicillin"]
    )
    
    # Add medicines
    meds = [
        Medicine("Warfarin", "5mg", "Once daily", "Dr. Smith", "2024-01-15"),
        Medicine("Ibuprofen", "400mg", "Twice daily", "Dr. Jones", "2024-01-16"),
        Medicine("Metformin", "1000mg", "Twice daily", "Dr. Brown", "2024-01-17"),
    ]
    
    for med in meds:
        patient.add_medicine(med)
    
    # Check conflicts
    detector = ConflictDetector()
    conflicts = detector.detect_conflicts(patient.get_active_medicines(), patient.patient_id)
    
    # Verify results
    assert len(patient.medications) == 3
    assert conflicts.has_conflicts
    assert conflicts.risk_score > 0
    
    # Get summary
    summary = detector.get_interaction_summary(conflicts)
    assert "interaction" in summary.lower()


if __name__ == "__main__":
    print("Running MediFlow tests...")
    print("\nNote: Run with pytest for full test suite")
    print("Command: python -m pytest test_mediflow.py -v")
    
    # Run basic tests
    test = TestMedicine()
    test.test_medicine_creation()
    test.test_medicine_to_dict()
    print("✓ Medicine tests passed")
    
    test = TestPatient()
    test.test_patient_creation()
    test.test_add_medicine()
    print("✓ Patient tests passed")
    
    test = TestConflictDetector()
    test.test_no_conflicts()
    test.test_critical_conflict()
    print("✓ ConflictDetector tests passed")
    
    test_integration_workflow()
    print("✓ Integration test passed")
    
    print("\n✅ All basic tests passed!")
