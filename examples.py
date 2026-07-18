"""
MediFlow Examples - Usage demonstrations
"""

import json
from mediflow import (
    Patient,
    Medicine,
    DocumentParser,
    ConflictDetector,
)


def example_1_parse_prescription():
    """
    Example 1: Parse a prescription document using vision API
    """
    print("\n" + "="*60)
    print("EXAMPLE 1: Parse Prescription Document")
    print("="*60)
    
    parser = DocumentParser()
    
    try:
        # Parse a prescription image
        extracted_data = parser.parse_document("path/to/prescription.jpg")
        
        print("\nExtracted Medicine Information:")
        print(json.dumps(extracted_data, indent=2))
        
        # Convert to Medicine object
        medicine = parser.parse_to_medicine_object("path/to/prescription.jpg")
        print(f"\nMedicine Object Created:")
        print(f"  Name: {medicine.name}")
        print(f"  Dosage: {medicine.dosage}")
        print(f"  Frequency: {medicine.frequency}")
        print(f"  Doctor: {medicine.doctor}")
        print(f"  Date: {medicine.date}")
        
    except FileNotFoundError:
        print("\n[NOTE] Prescription file not found.")
        print("To test this example, provide a valid prescription image path.")
        print("\nExample extracted data (simulated):")
        
        simulated_data = {
            "medicine_name": "Amoxicillin",
            "dosage": "500mg",
            "frequency": "Three times daily",
            "doctor": "Dr. John Smith",
            "date": "2024-01-15",
            "route": "oral",
            "duration": "7 days",
            "side_effects": ["nausea", "rash"],
            "notes": "Take with water"
        }
        print(json.dumps(simulated_data, indent=2))


def example_2_detect_conflicts():
    """
    Example 2: Detect drug interactions
    """
    print("\n" + "="*60)
    print("EXAMPLE 2: Detect Drug Interactions")
    print("="*60)
    
    # Create medicine list with potential conflicts
    medicines = [
        Medicine(
            name="Warfarin",
            dosage="5mg",
            frequency="Once daily",
            doctor="Dr. Smith",
            date="2024-01-15",
        ),
        Medicine(
            name="Ibuprofen",
            dosage="400mg",
            frequency="Twice daily",
            doctor="Dr. Jones",
            date="2024-01-16",
        ),
        Medicine(
            name="Aspirin",
            dosage="81mg",
            frequency="Once daily",
            doctor="Dr. Brown",
            date="2024-01-17",
        ),
    ]
    
    detector = ConflictDetector()
    conflicts = detector.detect_conflicts(medicines, patient_id="P001")
    
    print(f"\nConflict Detection Results:")
    print(f"  Patient ID: {conflicts.patient_id}")
    print(f"  Has Conflicts: {conflicts.has_conflicts}")
    print(f"  Risk Score: {conflicts.risk_score:.1%}")
    print(f"  Total Interactions: {len(conflicts.interactions)}")
    
    print(f"\nSeverity Breakdown:")
    breakdown = conflicts.get_severity_breakdown()
    for severity, count in breakdown.items():
        if count > 0:
            print(f"  {severity.upper()}: {count}")
    
    print(f"\nDetailed Interactions:")
    for i, interaction in enumerate(conflicts.interactions, 1):
        print(f"\n  {i}. {interaction.drug1} + {interaction.drug2}")
        print(f"     Type: {interaction.interaction_type}")
        print(f"     Severity: {interaction.severity.value.upper()}")
        print(f"     Description: {interaction.description}")
        print(f"     Recommendation: {interaction.recommendation}")
    
    # Print human-readable summary
    print("\n" + "-"*60)
    print("SUMMARY:")
    print("-"*60)
    print(detector.get_interaction_summary(conflicts))


def example_3_patient_management():
    """
    Example 3: Manage patient with medications
    """
    print("\n" + "="*60)
    print("EXAMPLE 3: Patient Management")
    print("="*60)
    
    # Create patient
    patient = Patient(
        patient_id="P001",
        name="Jane Doe",
        age=45,
        gender="Female",
        allergies=["Penicillin", "Sulfonamides"],
        medical_conditions=["Hypertension", "Type 2 Diabetes"],
    )
    
    print(f"\nPatient Profile:")
    print(f"  ID: {patient.patient_id}")
    print(f"  Name: {patient.name}")
    print(f"  Age: {patient.age}")
    print(f"  Allergies: {', '.join(patient.allergies)}")
    print(f"  Conditions: {', '.join(patient.medical_conditions)}")
    
    # Add medications
    meds = [
        Medicine(
            name="Lisinopril",
            dosage="10mg",
            frequency="Once daily",
            doctor="Dr. Smith",
            date="2024-01-10",
        ),
        Medicine(
            name="Metformin",
            dosage="1000mg",
            frequency="Twice daily",
            doctor="Dr. Smith",
            date="2024-01-10",
        ),
        Medicine(
            name="Simvastatin",
            dosage="20mg",
            frequency="Once daily at night",
            doctor="Dr. Jones",
            date="2024-01-12",
        ),
    ]
    
    for med in meds:
        patient.add_medicine(med)
    
    print(f"\nMedications ({len(patient.get_active_medicines())}):")
    for med in patient.get_active_medicines():
        print(f"  • {med.name} {med.dosage} - {med.frequency}")
    
    # Check for conflicts
    detector = ConflictDetector()
    conflicts = detector.detect_conflicts(patient.get_active_medicines(), patient.patient_id)
    
    print(f"\nConflict Analysis:")
    print(f"  Has Interactions: {conflicts.has_conflicts}")
    if not conflicts.has_conflicts:
        print(f"  ✓ All medications are safe to use together")
    
    # Output as JSON
    print(f"\nPatient JSON Output:")
    print(json.dumps(json.loads(patient.to_json()), indent=2)[:500] + "...")


def example_4_workflow_integration():
    """
    Example 4: Complete workflow - Parse, Check Conflicts, Store Patient
    """
    print("\n" + "="*60)
    print("EXAMPLE 4: Complete Workflow")
    print("="*60)
    
    print("\nWorkflow Steps:")
    print("1. Create patient record")
    print("2. Parse prescription documents")
    print("3. Add medicines to patient profile")
    print("4. Check for drug interactions")
    print("5. Generate safety report")
    
    # Step 1: Create patient
    patient = Patient(
        patient_id="P002",
        name="John Smith",
        age=62,
        gender="Male",
        allergies=["Aspirin"],
    )
    print(f"\n✓ Patient created: {patient.name} (ID: {patient.patient_id})")
    
    # Step 2-3: Simulate parsed prescriptions
    prescription_files = [
        {"path": "prescription_1.jpg", "expected": None},  # Would parse with DocumentParser
        {"path": "prescription_2.jpg", "expected": None},
    ]
    
    # For demo, add medicines directly
    demo_medicines = [
        Medicine(
            name="Warfarin",
            dosage="5mg",
            frequency="Once daily",
            doctor="Dr. Anderson",
            date="2024-01-14",
        ),
        Medicine(
            name="Lisinopril",
            dosage="10mg",
            frequency="Once daily",
            doctor="Dr. Anderson",
            date="2024-01-14",
        ),
    ]
    
    for med in demo_medicines:
        patient.add_medicine(med)
    print(f"✓ Added {len(demo_medicines)} medicines to patient record")
    
    # Step 4: Check for interactions
    detector = ConflictDetector()
    conflicts = detector.detect_conflicts(patient.get_active_medicines(), patient.patient_id)
    print(f"✓ Conflict analysis completed")
    
    # Step 5: Generate report
    print(f"\n" + "="*60)
    print("MEDICATION SAFETY REPORT")
    print("="*60)
    print(f"Patient: {patient.name} (ID: {patient.patient_id})")
    print(f"Generated: {conflicts.analyzed_at}")
    print(f"\nRisk Assessment:")
    print(f"  Risk Score: {conflicts.risk_score:.1%}")
    print(f"  Status: {'⚠ HIGH RISK' if conflicts.risk_score > 0.5 else '✓ LOW RISK'}")
    print(f"\nMedications on File: {len(patient.medications)}")
    print(f"Interactions Found: {len(conflicts.interactions)}")
    
    if conflicts.interactions:
        print(f"\nAction Required:")
        for interaction in conflicts.interactions:
            print(f"  → {interaction.recommendation}")


def example_5_json_api_response():
    """
    Example 5: JSON API Response Format (for integration with Nexen)
    """
    print("\n" + "="*60)
    print("EXAMPLE 5: API Response Formats")
    print("="*60)
    
    # Document parsing response
    parser_response = {
        "status": "success",
        "data": {
            "medicine_name": "Amoxicillin",
            "dosage": "500mg",
            "frequency": "Three times daily",
            "doctor": "Dr. Smith",
            "date": "2024-01-15",
            "route": "oral",
            "duration": "7 days",
        },
        "timestamp": "2024-01-15T10:30:00Z"
    }
    
    print("\nDocument Parser Response:")
    print(json.dumps(parser_response, indent=2))
    
    # Conflict detection response
    medicines = [
        Medicine("Warfarin", "5mg", "Once daily", "Dr. Smith", "2024-01-15"),
        Medicine("Ibuprofen", "400mg", "Twice daily", "Dr. Jones", "2024-01-16"),
    ]
    
    detector = ConflictDetector()
    conflicts = detector.detect_conflicts(medicines, patient_id="P001")
    
    conflict_response = {
        "status": "success",
        "data": json.loads(conflicts.to_json()),
        "timestamp": conflicts.analyzed_at
    }
    
    print("\nConflict Detection Response:")
    print(json.dumps(conflict_response, indent=2))


if __name__ == "__main__":
    print("\n" + "="*60)
    print("MediFlow Backend Examples")
    print("="*60)
    
    # Run examples
    example_1_parse_prescription()
    example_2_detect_conflicts()
    example_3_patient_management()
    example_4_workflow_integration()
    example_5_json_api_response()
    
    print("\n" + "="*60)
    print("All examples completed!")
    print("="*60 + "\n")
