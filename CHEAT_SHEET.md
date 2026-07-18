# MediFlow Cheat Sheet

Quick reference for common tasks.

## Installation

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add ANTHROPIC_API_KEY
```

## Parse Prescription

```python
from mediflow import DocumentParser

parser = DocumentParser()

# Get dictionary
data = parser.parse_document("prescription.jpg")
print(data["medicine_name"])

# Get Medicine object
medicine = parser.parse_to_medicine_object("prescription.jpg")
print(medicine.name)
```

## Detect Conflicts

```python
from mediflow import Medicine, ConflictDetector

meds = [
    Medicine("Warfarin", "5mg", "Daily", "Dr. Smith", "2024-01-15"),
    Medicine("Ibuprofen", "400mg", "Twice daily", "Dr. Jones", "2024-01-16"),
]

detector = ConflictDetector()
conflicts = detector.detect_conflicts(meds)

print(f"Has conflicts: {conflicts.has_conflicts}")
print(f"Risk score: {conflicts.risk_score:.1%}")
print(detector.get_interaction_summary(conflicts))
```

## Manage Patient

```python
from mediflow import Patient, Medicine

patient = Patient(
    patient_id="P001",
    name="John Doe",
    age=45,
    allergies=["Penicillin"],
    medical_conditions=["Hypertension"]
)

med = Medicine("Lisinopril", "10mg", "Daily", "Dr. Smith", "2024-01-15")
patient.add_medicine(med)

active_meds = patient.get_active_medicines()
patient.remove_medicine("Medicine Name")
```

## Export to JSON

```python
# Medicine
json_str = medicine.to_json()
medicine = Medicine.from_dict(data)

# Patient
json_str = patient.to_json()
patient = Patient.from_dict(data)

# Conflicts
json_str = conflicts.to_json()
```

## Check Single Interaction

```python
drug1 = Medicine("Aspirin", "81mg", "Daily", "Dr. A", "2024-01-15")
drug2 = Medicine("Ibuprofen", "400mg", "Twice", "Dr. B", "2024-01-16")

detector = ConflictDetector()
interactions = detector._check_interaction_pair(drug1, drug2)

if interactions:
    for interaction in interactions:
        print(f"{interaction.drug1} + {interaction.drug2}")
        print(f"Severity: {interaction.severity.value}")
        print(f"Recommendation: {interaction.recommendation}")
```

## Severity Levels

```python
from mediflow.models import SeverityLevel

SeverityLevel.CRITICAL   # 3 (highest)
SeverityLevel.HIGH       # 2
SeverityLevel.MODERATE   # 1
SeverityLevel.LOW        # 0 (lowest)
```

## Error Handling

```python
try:
    parser = DocumentParser()
    medicine = parser.parse_to_medicine_object("prescription.jpg")
except FileNotFoundError:
    print("File not found")
except ValueError as e:
    print(f"Invalid input: {e}")
except Exception as e:
    print(f"Error: {e}")
```

## Configuration

```python
from mediflow.config import Config

# Get model config
config = Config.get_model_config()

# Validate
Config.validate()

# Access constants
print(Config.MAX_FILE_SIZE_MB)
print(Config.SUPPORTED_FORMATS)
print(Config.VISION_MODEL)
```

## Common Patterns

### Parse and Check
```python
parser = DocumentParser()
med = parser.parse_to_medicine_object("prescription.jpg")

detector = ConflictDetector()
conflicts = detector.detect_conflicts([med])
```

### Add to Patient
```python
patient = Patient(patient_id="P001", name="Jane Doe")
med = parser.parse_to_medicine_object("prescription.jpg")
patient.add_medicine(med)
```

### Full Workflow
```python
# Parse
medicine = parser.parse_to_medicine_object("prescription.jpg")

# Add to patient
patient.add_medicine(medicine)

# Check conflicts
conflicts = detector.detect_conflicts(patient.get_active_medicines())

# Get summary
summary = detector.get_interaction_summary(conflicts)
```

### API Response
```python
import json

result = {
    "status": "success",
    "data": json.loads(conflicts.to_json()),
    "timestamp": conflicts.analyzed_at
}

print(json.dumps(result, indent=2))
```

## Supported Drug Classes

**NSAIDs**: Ibuprofen, Naproxen, Aspirin, Ketoprofen
**Anticoagulants**: Warfarin, Apixaban, Rivaroxaban, Dabigatran
**Statins**: Simvastatin, Atorvastatin, Lovastatin, Pravastatin
**Antibiotics**: Fluconazole, Clarithromycin, Ciprofloxacin
**Opioids**: Morphine, Oxycodone, Hydrocodone, Codeine
**Benzodiazepines**: Diazepam, Alprazolam, Lorazepam, Clonazepam
**ACE Inhibitors**: Lisinopril, Enalapril, Ramipril
**Others**: Metformin, Potassium, Tizanidine

## Supported File Formats

- PDF (.pdf)
- JPEG (.jpg, .jpeg)
- PNG (.png)
- GIF (.gif)
- WebP (.webp)

**Max Size**: 50MB

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "ANTHROPIC_API_KEY is required" | Set in .env file |
| "Unsupported format: .txt" | Use supported formats (.pdf, .jpg, .png, etc.) |
| "File too large" | Reduce file size or adjust MAX_FILE_SIZE_MB |
| "Cannot parse prescription" | Check image quality, try cropping prescription area |
| Import errors | Run `pip install -r requirements.txt` |

## Files & Folders

```
mediflow/
  ├── __init__.py        - Package exports
  ├── config.py          - Configuration
  ├── models.py          - Data models
  ├── parser.py          - Document parser
  └── detector.py        - Conflict detector

README.md               - Main docs
QUICKSTART.md          - 5-min setup
API_REFERENCE.md       - Full API docs
DEPLOYMENT.md          - Deploy guide
examples.py            - 5 examples
test_mediflow.py       - Unit tests
```

## Environment Variables

```bash
# Required
ANTHROPIC_API_KEY=sk-ant-xxxxx

# Optional
LOG_LEVEL=INFO                      # INFO, DEBUG, WARNING, ERROR
```

## Running Examples

```bash
# All examples
python examples.py

# Run tests
python test_mediflow.py
python -m pytest test_mediflow.py -v
```

## Key Classes

| Class | File | Purpose |
|-------|------|---------|
| `DocumentParser` | parser.py | Parse prescriptions |
| `ConflictDetector` | detector.py | Detect interactions |
| `Medicine` | models.py | Medicine data |
| `Patient` | models.py | Patient data |
| `ConflictDetection` | models.py | Analysis result |
| `DrugInteraction` | models.py | Interaction detail |
| `SeverityLevel` | models.py | Severity enum |
| `Config` | config.py | Configuration |

## Key Methods

| Method | Returns | Purpose |
|--------|---------|---------|
| `parse_document()` | dict | Extract from prescription |
| `parse_to_medicine_object()` | Medicine | Extract to object |
| `detect_conflicts()` | ConflictDetection | Find interactions |
| `get_interaction_summary()` | str | Human-readable report |
| `add_medicine()` | None | Add to patient |
| `get_active_medicines()` | List[Medicine] | Get patient meds |
| `to_json()` | str | Export to JSON |
| `to_dict()` | dict | Export to dict |

## Testing Your Integration

```python
# Verify installation
from mediflow import DocumentParser, ConflictDetector
print("✓ Installation successful")

# Test conflict detection
from mediflow import Medicine
meds = [
    Medicine("Warfarin", "5mg", "Daily", "Dr. A", "2024-01-15"),
    Medicine("Ibuprofen", "400mg", "Twice", "Dr. B", "2024-01-16"),
]
detector = ConflictDetector()
conflicts = detector.detect_conflicts(meds)
assert conflicts.has_conflicts
print("✓ Conflict detection working")

# Test patient management
from mediflow import Patient
patient = Patient(patient_id="P001", name="Test")
patient.add_medicine(meds[0])
assert len(patient.medications) == 1
print("✓ Patient management working")

print("\n✅ All systems operational!")
```

## Common Interactions (Examples)

| Drug 1 | Drug 2 | Severity | Issue |
|--------|--------|----------|-------|
| Warfarin | Ibuprofen | HIGH | Increased bleeding |
| Aspirin | Ibuprofen | CRITICAL | GI bleeding risk |
| Ibuprofen | Warfarin | HIGH | Bleeding risk |
| Morphine | Benzodiazepine | CRITICAL | Respiratory depression |
| Simvastatin | Clarithromycin | HIGH | Myopathy risk |
| Fluconazole | Warfarin | HIGH | Anticoagulant increase |

## Next Steps

1. **Read**: QUICKSTART.md (5 min)
2. **Run**: examples.py (2 min)
3. **Learn**: API_REFERENCE.md (15 min)
4. **Test**: test_mediflow.py (5 min)
5. **Deploy**: DEPLOYMENT.md (varies)

---

For more information:
- **Quick Start**: See QUICKSTART.md
- **Full API**: See API_REFERENCE.md
- **Deploy**: See DEPLOYMENT.md
- **Examples**: Run examples.py
