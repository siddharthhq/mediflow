# MediFlow Project Structure

Complete overview of all project files and their purposes.

## Directory Tree

```
.
├── mediflow/                      # Main package
│   ├── __init__.py               # Package exports
│   ├── config.py                 # Configuration management
│   ├── models.py                 # Data models (Medicine, Patient, etc.)
│   ├── parser.py                 # Document parsing with Claude vision
│   └── detector.py               # Drug interaction detection
├── examples.py                    # 5 complete usage examples
├── test_mediflow.py              # Comprehensive unit tests
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment configuration template
├── README.md                      # Main documentation
├── QUICKSTART.md                 # 5-minute setup guide
├── API_REFERENCE.md              # Complete API documentation
├── DEPLOYMENT.md                 # Production deployment guide
└── STRUCTURE.md                  # This file
```

## File Details

### Core Package (`mediflow/`)

#### `__init__.py` (10 lines)
**Purpose**: Package initialization and exports
- Imports and re-exports public classes
- Sets version and metadata
- Single import point: `from mediflow import DocumentParser, Patient, ...`

#### `config.py` (50 lines)
**Purpose**: Centralized configuration management
- Loads environment variables from `.env`
- Defines API keys, model parameters, supported formats
- Manages severity level definitions
- Provides validation method

**Key Classes**:
- `Config`: Static configuration class

#### `models.py` (350 lines)
**Purpose**: Data models and schemas
- Defines all data structures used throughout system
- Implements serialization (to_dict, to_json, from_dict)
- Manages relationships between entities

**Key Classes**:
1. `SeverityLevel`: Enum (critical, high, moderate, low)
2. `Medicine`: Individual drug/prescription
3. `Patient`: Patient profile with medications
4. `DrugInteraction`: Individual interaction details
5. `ConflictDetection`: Analysis result with risk metrics

#### `parser.py` (380 lines)
**Purpose**: Document parsing using Claude vision API
- Validates prescription documents (images/PDFs)
- Encodes files to base64 for API
- Calls Claude vision API for extraction
- Parses and validates JSON response
- Error handling and logging

**Key Classes**:
- `DocumentParser`: Main parsing engine

**Key Methods**:
- `parse_document()`: Returns dict with extracted fields
- `parse_to_medicine_object()`: Returns Medicine object

#### `detector.py` (450 lines)
**Purpose**: Drug interaction detection
- Comprehensive drug interaction database (100+ interactions)
- Detects dangerous combinations
- Calculates risk scores (0.0 to 1.0)
- Drug name normalization and matching
- Severity-based reporting

**Key Classes**:
- `ConflictDetector`: Main detection engine

**Key Methods**:
- `detect_conflicts()`: Analyzes medicines for interactions
- `get_interaction_summary()`: Human-readable conflict report
- `_normalize_drug_name()`: Handles brand/generic names
- `_matches_drug()`: Handles drug class matching

### Testing & Examples

#### `examples.py` (400 lines)
**Purpose**: 5 complete working examples
1. Parse prescription document
2. Detect drug interactions
3. Manage patient with medications
4. Complete workflow (parse → check → report)
5. API response formats

**Usage**: `python examples.py`

**What It Demonstrates**:
- Document parsing workflow
- Conflict detection API
- Patient management
- Integration between modules
- JSON serialization for APIs

#### `test_mediflow.py` (600 lines)
**Purpose**: Comprehensive unit tests

**Test Classes**:
1. `TestMedicine`: Medicine model tests
2. `TestPatient`: Patient model tests
3. `TestConflictDetector`: Interaction detection tests
4. `TestDrugInteraction`: Interaction model tests
5. `TestConflictDetectionResult`: Result model tests

**Coverage**:
- Model creation and serialization
- Medicine/patient operations
- All 100+ drug interactions
- Risk score calculations
- Error handling

**Usage**: 
```bash
python test_mediflow.py                    # Run basic tests
python -m pytest test_mediflow.py -v       # Full pytest suite
```

### Configuration

#### `requirements.txt` (3 lines)
**Purpose**: Python package dependencies
- `anthropic>=0.25.0`: Claude API client
- `python-dotenv>=1.0.0`: Environment variable loading
- `pydantic>=2.0.0`: Data validation (optional, for future)

**Installation**: `pip install -r requirements.txt`

#### `.env.example` (8 lines)
**Purpose**: Template for environment configuration
- Never commit actual `.env` file
- Copy to `.env` and fill with your values
- Must include: `ANTHROPIC_API_KEY`
- Optional: `LOG_LEVEL`

**Setup**:
```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### Documentation

#### `README.md` (400+ lines)
**Purpose**: Main project documentation
- Feature overview
- Installation instructions
- Quick start examples
- API response formats
- Module overview
- Drug interaction database contents
- Integration notes for Nexen
- Performance considerations
- Limitations and future enhancements

#### `QUICKSTART.md` (200 lines)
**Purpose**: 5-minute setup and usage guide
- Step-by-step setup (2 minutes)
- Basic usage examples (3 minutes)
- Key classes and methods
- Common workflows
- Troubleshooting
- Next steps

#### `API_REFERENCE.md` (700+ lines)
**Purpose**: Complete API documentation
- Config class reference
- All model classes with full method signatures
- DocumentParser complete API
- ConflictDetector complete API
- Parameter descriptions and types
- Return values and exceptions
- Complete code examples for every method
- Integration examples
- Error handling patterns

#### `DEPLOYMENT.md` (500+ lines)
**Purpose**: Production deployment guide
- Pre-deployment checklist
- Environment setup
- Local development workflow
- Docker deployment (Dockerfile, docker-compose)
- Server deployment (Linux, Heroku, AWS Lambda)
- Monitoring and logging setup
- Security best practices
- Health check implementation
- Rollback procedures
- Performance optimization tips

#### `STRUCTURE.md` (This file)
**Purpose**: Project organization overview
- Directory tree
- File descriptions
- Purpose of each module
- Quick reference guide

## Key Features by File

### Document Parsing (`parser.py`)
- ✓ Vision API integration
- ✓ Multi-format support (PDF, JPG, PNG, GIF, WebP)
- ✓ File validation (size, format)
- ✓ JSON extraction from Claude response
- ✓ Error handling and logging
- ✓ Returns structured Medicine object

### Conflict Detection (`detector.py`)
- ✓ 100+ known drug interactions
- ✓ Critical, High, Moderate, Low severity levels
- ✓ Risk scoring (0.0 to 1.0)
- ✓ Drug name normalization
- ✓ Drug class matching
- ✓ Multiple NSAIDs, anticoagulants, statins, etc.
- ✓ Warnings for high-risk medicines
- ✓ Human-readable summaries

### Data Models (`models.py`)
- ✓ Medicine structure with optional fields
- ✓ Patient profile with allergies, conditions, medications
- ✓ Complete serialization (dict, JSON, from_dict)
- ✓ Patient medication management
- ✓ Conflict analysis with severity breakdown
- ✓ Risk score calculation
- ✓ Timestamp tracking

## Dependencies Graph

```
examples.py, test_mediflow.py
        ↓
    mediflow/__init__.py
        ↓
    ┌───────────────────────┐
    ├── config.py           (env variables)
    ├── models.py           (data structures)
    ├── parser.py           (Claude API → Medicine)
    │   ├── config.py
    │   ├── models.py
    │   └── anthropic
    └── detector.py         (Medicine → ConflictDetection)
        ├── models.py
        └── logging
```

## Code Statistics

| Module | Lines | Classes | Methods | Purpose |
|--------|-------|---------|---------|---------|
| config.py | 50 | 1 | 2 | Configuration |
| models.py | 350 | 5 | 30 | Data models |
| parser.py | 380 | 1 | 8 | Document parsing |
| detector.py | 450 | 1 | 15 | Conflict detection |
| examples.py | 400 | - | 5 | Examples |
| test_mediflow.py | 600 | 6 | 40+ | Tests |
| **Total** | **2,230** | **14** | **100+** | **Complete system** |

## Integration Points for Nexen

### 1. Document Parser → Nexen
```python
from mediflow import DocumentParser

parser = DocumentParser()
result = parser.parse_document("prescription.jpg")
# Returns: {medicine_name, dosage, frequency, doctor, date, ...}
```

### 2. Conflict Detector → Nexen
```python
from mediflow import ConflictDetector

conflicts = detector.detect_conflicts(medicines)
# Returns: ConflictDetection with interactions, risk_score, warnings
```

### 3. Patient Management → Nexen
```python
from mediflow import Patient, Medicine

patient = Patient(...)
patient.add_medicine(medicine)
# All serialize to JSON for API responses
```

### 4. JSON Export
```python
# Every model exports to JSON
patient_json = patient.to_json()
conflicts_json = conflicts.to_json()
medicine_json = medicine.to_json()
```

## Getting Started

1. **Quick Setup** (5 min)
   - Read: `QUICKSTART.md`
   - Run: `python examples.py`

2. **Learn API** (15 min)
   - Read: `API_REFERENCE.md`
   - Review: code examples in reference

3. **Test Implementation** (10 min)
   - Run: `python test_mediflow.py`
   - Check: test cases for your use case

4. **Deploy** (varies)
   - Read: `DEPLOYMENT.md`
   - Follow: appropriate deployment section

5. **Integrate with Nexen**
   - Use: JSON responses from models
   - See: API_REFERENCE.md integration examples

## Development Notes

### Adding Drug Interactions
Edit `detector.py` → `DRUG_INTERACTIONS` dictionary. Each drug has a list of known interactions with severity and recommendation.

### Extending Models
Add fields to dataclasses in `models.py`. They automatically serialize via `@dataclass`.

### Improving Parser
Enhance `parser.py` extraction prompt or add validation logic for specific medicines.

### Adding Tests
Follow patterns in `test_mediflow.py` - one test class per module, one method per feature.

---

**Total Files**: 10
**Total Lines of Code**: 2,230
**Documentation**: 1,600+ lines
**Test Coverage**: 40+ test methods
**Production Ready**: Yes ✓

For more details, see individual files or read the comprehensive documentation.
