# MediFlow API Reference

Complete API documentation for MediFlow modules and classes.

## Table of Contents
1. [Config](#config)
2. [Models](#models)
3. [DocumentParser](#documentparser)
4. [ConflictDetector](#conflictdetector)

---

## Config

### Overview
Central configuration management for MediFlow application.

### Class: `Config`

**Location**: `mediflow/config.py`

#### Class Variables

```python
ANTHROPIC_API_KEY: str
```
Your Anthropic API key (from environment or .env file).

```python
VISION_MODEL: str = "claude-3-5-sonnet-20241022"
```
Claude model for prescription analysis.

```python
MAX_FILE_SIZE_MB: int = 50
```
Maximum file upload size in megabytes.

```python
SUPPORTED_FORMATS: tuple = (".pdf", ".jpg", ".jpeg", ".png", ".gif", ".webp")
```
Supported document formats.

```python
CONFLICT_SEVERITY_LEVELS: dict
```
Severity level mapping:
- `critical`: 3 (highest risk)
- `high`: 2
- `moderate`: 1
- `low`: 0

#### Methods

**`validate() -> None`**
Validates required configuration. Raises `ValueError` if `ANTHROPIC_API_KEY` is missing.

```python
Config.validate()  # Raises if API key not set
```

**`get_model_config() -> dict`**
Returns Claude API configuration.

```python
config = Config.get_model_config()
# Returns:
# {
#     "model": "claude-3-5-sonnet-20241022",
#     "max_tokens": 2048
# }
```

---

## Models

### Overview
Data models for MediFlow components.

### Class: `Medicine`

**Location**: `mediflow/models.py`

Medicine/drug information.

#### Constructor

```python
Medicine(
    name: str,
    dosage: str,
    frequency: str,
    doctor: str,
    date: str,
    route: Optional[str] = None,
    duration: Optional[str] = None,
    side_effects: Optional[List[str]] = None,
    notes: Optional[str] = None
)
```

#### Attributes

| Attribute | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` | str | Yes | Medicine/drug name |
| `dosage` | str | Yes | e.g., "500mg", "10 units" |
| `frequency` | str | Yes | e.g., "twice daily", "every 8 hours" |
| `doctor` | str | Yes | Prescribing doctor's name |
| `date` | str | Yes | Prescription date (YYYY-MM-DD) |
| `route` | str | No | e.g., "oral", "intravenous", "topical" |
| `duration` | str | No | e.g., "7 days", "2 weeks" |
| `side_effects` | List[str] | No | List of mentioned side effects |
| `notes` | str | No | Additional clinical notes |

#### Methods

**`to_dict() -> dict`**
Convert medicine to dictionary.

```python
med = Medicine("Amoxicillin", "500mg", "Thrice daily", "Dr. Smith", "2024-01-15")
data = med.to_dict()
# {
#     "name": "Amoxicillin",
#     "dosage": "500mg",
#     ...
# }
```

**`to_json() -> str`**
Convert medicine to JSON string.

```python
json_str = med.to_json()
```

**`from_dict(data: dict) -> Medicine`** (classmethod)
Create Medicine from dictionary.

```python
data = {"name": "Aspirin", "dosage": "81mg", ...}
medicine = Medicine.from_dict(data)
```

#### Example

```python
from mediflow import Medicine

med = Medicine(
    name="Ibuprofen",
    dosage="400mg",
    frequency="Every 6 hours",
    doctor="Dr. Johnson",
    date="2024-01-15",
    route="oral",
    duration="5 days",
    side_effects=["nausea", "headache"],
    notes="Take with food"
)

print(med.name)  # "Ibuprofen"
print(med.to_json())
```

---

### Class: `Patient`

**Location**: `mediflow/models.py`

Patient profile with medications.

#### Constructor

```python
Patient(
    patient_id: str,
    name: str,
    age: Optional[int] = None,
    gender: Optional[str] = None,
    allergies: List[str] = None,
    medical_conditions: List[str] = None,
    medications: List[Medicine] = None,
    created_at: str = None,
    updated_at: str = None
)
```

#### Attributes

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `patient_id` | str | Required | Unique patient identifier |
| `name` | str | Required | Patient's full name |
| `age` | int | None | Patient age in years |
| `gender` | str | None | "Male", "Female", or other |
| `allergies` | List[str] | [] | Known allergies |
| `medical_conditions` | List[str] | [] | Chronic/current conditions |
| `medications` | List[Medicine] | [] | Current medications |
| `created_at` | str | now() | Record creation timestamp |
| `updated_at` | str | now() | Last modification timestamp |

#### Methods

**`add_medicine(medicine: Medicine) -> None`**
Add medicine to patient's medications.

```python
patient = Patient(patient_id="P001", name="John Doe")
med = Medicine("Lisinopril", "10mg", "Daily", "Dr. Smith", "2024-01-15")
patient.add_medicine(med)
```

**`remove_medicine(medicine_name: str) -> bool`**
Remove medicine by name. Returns True if removed, False if not found.

```python
removed = patient.remove_medicine("Aspirin")
```

**`get_active_medicines() -> List[Medicine]`**
Get all current medications.

```python
meds = patient.get_active_medicines()
```

**`to_dict() -> dict`**
Convert patient to dictionary.

```python
data = patient.to_dict()
```

**`to_json() -> str`**
Convert patient to JSON string.

```python
json_str = patient.to_json()
```

**`from_dict(data: dict) -> Patient`** (classmethod)
Create Patient from dictionary.

```python
data = {"patient_id": "P001", "name": "Jane Doe", ...}
patient = Patient.from_dict(data)
```

#### Example

```python
from mediflow import Patient, Medicine

patient = Patient(
    patient_id="P001",
    name="Alice Smith",
    age=45,
    gender="Female",
    allergies=["Penicillin"],
    medical_conditions=["Hypertension", "Diabetes"]
)

med = Medicine(
    name="Metformin",
    dosage="1000mg",
    frequency="Twice daily",
    doctor="Dr. Brown",
    date="2024-01-15"
)
patient.add_medicine(med)

print(patient.name)
print(len(patient.medications))
```

---

### Class: `SeverityLevel`

**Location**: `mediflow/models.py`

Enum for drug interaction severity.

#### Values

```python
SeverityLevel.CRITICAL  # "critical" - Highest risk
SeverityLevel.HIGH      # "high"
SeverityLevel.MODERATE  # "moderate"
SeverityLevel.LOW       # "low" - Lowest risk
```

---

### Class: `DrugInteraction`

**Location**: `mediflow/models.py`

Individual drug interaction details.

#### Constructor

```python
DrugInteraction(
    drug1: str,
    drug2: str,
    interaction_type: str,
    description: str,
    severity: SeverityLevel,
    recommendation: str
)
```

#### Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `drug1` | str | First drug name |
| `drug2` | str | Second drug name |
| `interaction_type` | str | e.g., "Duplication", "Interaction" |
| `description` | str | Clinical description |
| `severity` | SeverityLevel | Risk level |
| `recommendation` | str | Clinical recommendation |

#### Methods

**`to_dict() -> dict`**
Convert to dictionary.

```python
interaction = DrugInteraction(
    drug1="Warfarin",
    drug2="Ibuprofen",
    interaction_type="Interaction",
    description="NSAIDs increase bleeding risk",
    severity=SeverityLevel.HIGH,
    recommendation="Monitor INR closely"
)

data = interaction.to_dict()
```

---

### Class: `ConflictDetection`

**Location**: `mediflow/models.py`

Result of conflict detection analysis.

#### Constructor

```python
ConflictDetection(
    patient_id: str,
    analyzed_at: str = None,
    has_conflicts: bool = False,
    interactions: List[DrugInteraction] = None,
    warnings: List[str] = None,
    risk_score: float = 0.0
)
```

#### Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `patient_id` | str | Associated patient ID |
| `analyzed_at` | str | Analysis timestamp |
| `has_conflicts` | bool | Whether conflicts detected |
| `interactions` | List | Found drug interactions |
| `warnings` | List[str] | Additional warnings |
| `risk_score` | float | Overall risk (0.0 to 1.0) |

#### Methods

**`add_interaction(interaction: DrugInteraction) -> None`**
Add an interaction and update risk score.

```python
conflicts.add_interaction(interaction)
```

**`add_warning(warning: str) -> None`**
Add a warning message.

```python
conflicts.add_warning("Patient on anticoagulant therapy")
```

**`get_severity_breakdown() -> dict`**
Get interaction count by severity.

```python
breakdown = conflicts.get_severity_breakdown()
# {
#     "critical": 1,
#     "high": 2,
#     "moderate": 0,
#     "low": 0
# }
```

**`to_dict() -> dict`**
Convert to dictionary.

**`to_json() -> str`**
Convert to JSON string.

```python
json_str = conflicts.to_json()
```

---

## DocumentParser

### Overview
Parse prescription documents using Claude vision API.

### Class: `DocumentParser`

**Location**: `mediflow/parser.py`

#### Constructor

```python
DocumentParser(api_key: Optional[str] = None)
```

**Parameters**:
- `api_key`: Anthropic API key (defaults to config)

**Raises**: `ValueError` if no API key available

#### Methods

**`parse_document(document_path: str) -> dict`**
Parse prescription document and extract medicine information.

**Parameters**:
- `document_path`: Path to prescription image or PDF

**Returns**: Dictionary with extracted medicine data

**Raises**:
- `FileNotFoundError`: Document not found
- `ValueError`: Unsupported format or file too large
- `anthropic.APIError`: Claude API error

**Extracted Fields**:
```python
{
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
```

```python
from mediflow import DocumentParser

parser = DocumentParser()
result = parser.parse_document("prescription.jpg")
print(result["medicine_name"])
```

**`parse_to_medicine_object(document_path: str) -> Medicine`**
Parse document and return Medicine object directly.

```python
medicine = parser.parse_to_medicine_object("prescription.jpg")
print(medicine.name)
```

#### Configuration

**Supported Formats**: `.pdf`, `.jpg`, `.jpeg`, `.png`, `.gif`, `.webp`

**Max File Size**: 50MB (configurable in `Config`)

**Vision Model**: `claude-3-5-sonnet-20241022`

#### Example

```python
from mediflow import DocumentParser, Medicine

parser = DocumentParser()

# Parse and get dictionary
data = parser.parse_document("my_prescription.jpg")
print(f"Prescribed: {data['medicine_name']}")
print(f"Dosage: {data['dosage']}")

# Parse and get Medicine object
medicine = parser.parse_to_medicine_object("my_prescription.jpg")
print(f"Doctor: {medicine.doctor}")

# Use in workflow
from mediflow import Patient
patient = Patient(patient_id="P001", name="Patient Name")
patient.add_medicine(medicine)
```

---

## ConflictDetector

### Overview
Detect dangerous drug interactions and combinations.

### Class: `ConflictDetector`

**Location**: `mediflow/detector.py`

#### Constructor

```python
ConflictDetector()
```

No parameters required.

#### Methods

**`detect_conflicts(medicines: List[Medicine], patient_id: str = "unknown") -> ConflictDetection`**

Analyze medicines for dangerous interactions.

**Parameters**:
- `medicines`: List of Medicine objects
- `patient_id`: Patient identifier (optional)

**Returns**: ConflictDetection object with results

```python
from mediflow import Medicine, ConflictDetector

meds = [
    Medicine("Warfarin", "5mg", "Daily", "Dr. Smith", "2024-01-15"),
    Medicine("Ibuprofen", "400mg", "Twice daily", "Dr. Jones", "2024-01-16"),
]

detector = ConflictDetector()
conflicts = detector.detect_conflicts(meds, patient_id="P001")

print(f"Risk Score: {conflicts.risk_score:.1%}")
print(f"Interactions: {len(conflicts.interactions)}")
```

**`get_interaction_summary(conflicts: ConflictDetection) -> str`**

Generate human-readable conflict summary.

**Parameters**:
- `conflicts`: ConflictDetection object

**Returns**: Formatted summary string

```python
summary = detector.get_interaction_summary(conflicts)
print(summary)
# Output:
# ⚠ 1 interaction(s) detected
# Risk Score: 75.0%
#
# HIGH (1):
#   • Warfarin + Ibuprofen
#     NSAIDs increase bleeding risk...
```

#### Supported Interactions

**Drug Classes**:
- NSAIDs (Ibuprofen, Naproxen, Aspirin)
- Anticoagulants (Warfarin, Apixaban, Rivaroxaban)
- Statins (Simvastatin, Atorvastatin)
- Antibiotics (Fluconazole, Clarithromycin)
- Opioids (Morphine, Oxycodone)
- Benzodiazepines (Diazepam, Alprazolam)
- ACE Inhibitors (Lisinopril, Enalapril)

#### Example

```python
from mediflow import Patient, Medicine, ConflictDetector

# Create patient with medications
patient = Patient(patient_id="P001", name="Jane Doe")

meds = [
    Medicine("Simvastatin", "20mg", "Night", "Dr. A", "2024-01-15"),
    Medicine("Clarithromycin", "500mg", "Twice daily", "Dr. B", "2024-01-16"),
]

for med in meds:
    patient.add_medicine(med)

# Detect conflicts
detector = ConflictDetector()
conflicts = detector.detect_conflicts(patient.get_active_medicines())

# Check results
if conflicts.has_conflicts:
    print("⚠ Drug interactions detected!")
    for interaction in conflicts.interactions:
        print(f"  {interaction.drug1} + {interaction.drug2}: {interaction.recommendation}")
```

---

## Integration Examples

### Complete Workflow

```python
from mediflow import (
    Patient,
    Medicine,
    DocumentParser,
    ConflictDetector
)
import json

# 1. Parse prescription
parser = DocumentParser()
medicine_data = parser.parse_document("prescription.jpg")

# 2. Create patient
patient = Patient(
    patient_id="P001",
    name="John Doe",
    age=60,
    medical_conditions=["Hypertension"]
)

# 3. Add medicine
medicine = Medicine.from_dict(medicine_data)
patient.add_medicine(medicine)

# 4. Check for conflicts
detector = ConflictDetector()
conflicts = detector.detect_conflicts(patient.get_active_medicines())

# 5. Generate report
report = {
    "patient": json.loads(patient.to_json()),
    "medication_analysis": json.loads(conflicts.to_json()),
    "summary": detector.get_interaction_summary(conflicts)
}

print(json.dumps(report, indent=2))
```

### API Response Format

```python
# Successful parse
response = {
    "status": "success",
    "data": medicine_data,
    "timestamp": "2024-01-15T10:30:00Z"
}

# Conflict check
response = {
    "status": "success",
    "data": json.loads(conflicts.to_json()),
    "timestamp": conflicts.analyzed_at
}

# Error response
response = {
    "status": "error",
    "error": {
        "code": "INVALID_FILE",
        "message": "File format not supported",
        "details": "Supported: .pdf, .jpg, .png, .gif, .webp"
    },
    "timestamp": "2024-01-15T10:30:00Z"
}
```

---

## Error Handling

All exceptions follow standard Python patterns:

```python
try:
    medicine = parser.parse_document("prescription.jpg")
except FileNotFoundError:
    print("Prescription file not found")
except ValueError as e:
    print(f"Invalid file: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

Common exceptions:
- `FileNotFoundError`: Document doesn't exist
- `ValueError`: Invalid file format, size, or API response
- `anthropic.APIError`: Claude API request failed
- `json.JSONDecodeError`: Invalid response format

---

## Performance Notes

- **Document Parsing**: 2-5 seconds (depends on API latency)
- **Conflict Detection**: <100ms for up to 20 medicines
- **Memory Usage**: <50MB typical
- **Concurrent Requests**: Claude API rate limits apply

---

**Last Updated**: 2024-01-15
**Version**: 1.0.0
