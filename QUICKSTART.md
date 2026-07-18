# MediFlow Quick Start Guide

Get up and running with MediFlow in 5 minutes.

## 1. Setup (2 minutes)

```bash
# Install dependencies
pip install -r requirements.txt

# Configure API key
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

## 2. Basic Usage (3 minutes)

### Parse a Prescription

```python
from mediflow import DocumentParser, Medicine

parser = DocumentParser()

# Parse prescription image/PDF
result = parser.parse_document("path/to/prescription.jpg")

print(f"Medicine: {result['medicine_name']}")
print(f"Dosage: {result['dosage']}")
print(f"Frequency: {result['frequency']}")
```

### Check Drug Interactions

```python
from mediflow import Medicine, ConflictDetector

# Create medicines
meds = [
    Medicine("Warfarin", "5mg", "Once daily", "Dr. Smith", "2024-01-15"),
    Medicine("Ibuprofen", "400mg", "Twice daily", "Dr. Jones", "2024-01-16"),
]

# Detect conflicts
detector = ConflictDetector()
conflicts = detector.detect_conflicts(meds)

print(f"Risk Score: {conflicts.risk_score:.1%}")
print(detector.get_interaction_summary(conflicts))
```

### Manage Patient

```python
from mediflow import Patient, Medicine

patient = Patient(
    patient_id="P001",
    name="John Doe",
    age=45,
    allergies=["Penicillin"]
)

med = Medicine("Lisinopril", "10mg", "Once daily", "Dr. Smith", "2024-01-15")
patient.add_medicine(med)

# Check conflicts
conflicts = detector.detect_conflicts(patient.get_active_medicines())

# Export data
print(patient.to_json())
print(conflicts.to_json())
```

## Key Classes

### DocumentParser
```python
parser = DocumentParser(api_key="optional_override")

# Parse document
data = parser.parse_document("prescription.jpg")

# Get Medicine object directly
medicine = parser.parse_to_medicine_object("prescription.jpg")
```

### ConflictDetector
```python
detector = ConflictDetector()

# Detect interactions
conflicts = detector.detect_conflicts(medicines, patient_id="P001")

# Get summary
summary = detector.get_interaction_summary(conflicts)
```

### Medicine
```python
medicine = Medicine(
    name="Amoxicillin",
    dosage="500mg",
    frequency="Three times daily",
    doctor="Dr. Smith",
    date="2024-01-15",
    route="oral",  # Optional
    duration="7 days",  # Optional
    side_effects=["nausea"],  # Optional
    notes="Take with water"  # Optional
)

# Convert to dict/JSON
data = medicine.to_dict()
json_str = medicine.to_json()
```

### Patient
```python
patient = Patient(
    patient_id="P001",
    name="Jane Doe",
    age=45,
    gender="Female",
    allergies=["Penicillin", "Sulfa"],
    medical_conditions=["Hypertension", "Diabetes"]
)

# Add/remove medicines
patient.add_medicine(medicine)
patient.remove_medicine("Medicine Name")

# Get medicines
active_meds = patient.get_active_medicines()

# Export
patient.to_json()
```

### ConflictDetection Result
```python
conflicts = detector.detect_conflicts(medicines)

# Check results
print(conflicts.has_conflicts)
print(conflicts.risk_score)  # 0.0 to 1.0
print(conflicts.interactions)  # List of DrugInteraction
print(conflicts.warnings)  # List of warnings

# Get breakdown
breakdown = conflicts.get_severity_breakdown()
# {'critical': 1, 'high': 2, 'moderate': 0, 'low': 0}

# Export
conflicts.to_json()
```

## Common Workflows

### Workflow 1: Prescription to Conflict Check

```python
from mediflow import DocumentParser, ConflictDetector, Patient

# 1. Parse prescription
parser = DocumentParser()
medicine = parser.parse_to_medicine_object("prescription.jpg")

# 2. Add to patient
patient = Patient(patient_id="P001", name="John Doe")
patient.add_medicine(medicine)

# 3. Check for conflicts
detector = ConflictDetector()
conflicts = detector.detect_conflicts(patient.get_active_medicines())

# 4. Review results
if conflicts.has_conflicts:
    print(detector.get_interaction_summary(conflicts))
```

### Workflow 2: Batch Patient Setup

```python
from mediflow import Patient, Medicine, ConflictDetector

patients = []

# Create multiple patients
for i in range(5):
    p = Patient(
        patient_id=f"P{i:03d}",
        name=f"Patient {i}",
        age=40 + i
    )
    
    # Add some medicines
    meds = [
        Medicine(f"Drug{j}", "10mg", "Daily", "Dr. X", "2024-01-15")
        for j in range(2)
    ]
    for med in meds:
        p.add_medicine(med)
    
    patients.append(p)

# Check all
detector = ConflictDetector()
for patient in patients:
    conflicts = detector.detect_conflicts(patient.get_active_medicines())
    print(f"{patient.name}: Risk {conflicts.risk_score:.1%}")
```

## API Integration

All results export to JSON for API responses:

```python
import json

# Parse result
parse_result = parser.parse_document("prescription.jpg")
api_response = {
    "status": "success",
    "data": parse_result,
    "timestamp": "2024-01-15T10:30:00Z"
}
print(json.dumps(api_response))

# Conflict result
conflicts = detector.detect_conflicts(medicines)
api_response = {
    "status": "success",
    "data": json.loads(conflicts.to_json()),
    "timestamp": conflicts.analyzed_at
}
print(json.dumps(api_response))
```

## Troubleshooting

### "ANTHROPIC_API_KEY is required"
```bash
# Make sure .env is set up
cat .env
# Should have: ANTHROPIC_API_KEY=sk-ant-xxxxx
```

### "Unsupported format"
```python
# Only these formats supported:
# .pdf, .jpg, .jpeg, .png, .gif, .webp
```

### "File too large"
```python
# Default max: 50MB
# Configure in config.py if needed
```

## Next Steps

1. **Run Examples**: `python examples.py`
2. **Read Full Docs**: See `README.md`
3. **Check Interactions DB**: See `detector.py` DRUG_INTERACTIONS
4. **Integrate with Nexen**: Use JSON responses from models

## Need Help?

- See `examples.py` for complete working examples
- Check docstrings in source files
- Review `README.md` for detailed documentation
- Enable logging: `logging.basicConfig(level=logging.DEBUG)`
