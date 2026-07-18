# MediFlow Integration Guide

Complete guide to integrate MediFlow with your application.

---

## 🔌 Python Backend Integration

### Import All Modules
```python
from mediflow import (
    # Core
    DocumentParser,
    ConflictDetector,
    Patient,
    Medicine,
    
    # New modules
    build_patient_timeline,
    analyze_and_recommend_specialists,
    find_nearby_facilities,
)
```

### 1. Parse Prescription
```python
parser = DocumentParser()

# From image file
medicine_dict = parser.parse_document("prescription.jpg")

# Returns:
# {
#     "medicine_name": "Amoxicillin",
#     "dosage": "500mg",
#     "frequency": "Three times daily",
#     "doctor": "Dr. Smith",
#     "date": "2024-01-15",
#     "route": "oral",
#     "duration": "7 days",
#     "side_effects": ["nausea"],
#     "notes": "Take with water"
# }

# Or as Medicine object
medicine = parser.parse_to_medicine_object("prescription.jpg")
```

### 2. Check Conflicts
```python
detector = ConflictDetector()

medicines = [medicine_dict, ...]

# Detect interactions
conflicts = detector.detect_conflicts(medicines, patient_id="P001")

# Results
print(f"Has Conflicts: {conflicts.has_conflicts}")
print(f"Risk Score: {conflicts.risk_score:.1%}")
print(f"Interactions: {len(conflicts.interactions)}")

# Export
conflict_json = conflicts.to_json()
conflict_dict = conflicts.to_dict()

# Summary
summary = detector.get_interaction_summary(conflicts)
```

### 3. Build Timeline
```python
timeline = build_patient_timeline(medicines, consultations_list=None)

# Returns:
# {
#     "timeline": [
#         {
#             "date": "2024-01-15",
#             "type": "medicine_prescribed",
#             "medicine": "Amoxicillin",
#             "dosage": "500mg",
#             "frequency": "Three times daily",
#             "doctor": "Dr. Smith",
#             "duration_days": 7,
#             "end_date": "2024-01-22"
#         },
#         {
#             "date": "2024-01-22",
#             "type": "follow_up_due",
#             "action": "Refill/follow-up for Amoxicillin"
#         }
#     ]
# }
```

### 4. Recommend Specialists
```python
recommendations = analyze_and_recommend_specialists(medicines)

# Returns:
# {
#     "recommended_specialists": [
#         {
#             "specialty": "Infectious Disease",
#             "medicines": ["Amoxicillin"],
#             "urgency": "moderate"
#         }
#     ],
#     "urgency_breakdown": {
#         "critical": 0,
#         "high": 0,
#         "moderate": 1,
#         "routine": 0
#     },
#     "total_specialists": 1,
#     "total_medicines": 1
# }
```

### 5. Find Facilities
```python
# Find all nearby
facilities = find_nearby_facilities(
    latitude=40.7128,
    longitude=-74.0060,
    radius_km=5.0,
    limit=10
)

# Or specific type
pharmacies = find_nearby_facilities(
    latitude=40.7128,
    longitude=-74.0060,
    facility_type="pharmacy",
    radius_km=5.0
)

# By specialty
cardio_hospitals = find_facilities_by_specialty(
    specialty="Cardiology",
    latitude=40.7128,
    longitude=-74.0060,
    radius_km=10.0
)
```

---

## 🌐 REST API Integration (Flask)

### Basic Setup
```python
from flask import Flask, request, jsonify
from mediflow import *
import json

app = Flask(__name__)

# Enable CORS for frontend
from flask_cors import CORS
CORS(app)
```

### Endpoints

#### 1. Parse Document
```python
@app.route('/api/parse', methods=['POST'])
def parse_prescription():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    try:
        parser = DocumentParser()
        result = parser.parse_document(file.filename)
        return jsonify({
            'status': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 400
```

#### 2. Check Conflicts
```python
@app.route('/api/check-conflicts', methods=['POST'])
def check_conflicts():
    data = request.json
    medicines = data.get('medicines', [])
    patient_id = data.get('patient_id', 'unknown')
    
    try:
        detector = ConflictDetector()
        conflicts = detector.detect_conflicts(medicines, patient_id)
        
        return jsonify({
            'status': 'success',
            'data': json.loads(conflicts.to_json())
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 400
```

#### 3. Build Timeline
```python
@app.route('/api/timeline', methods=['POST'])
def get_timeline():
    data = request.json
    medicines = data.get('medicines', [])
    consultations = data.get('consultations')
    
    try:
        timeline = build_patient_timeline(medicines, consultations)
        return jsonify({
            'status': 'success',
            'data': timeline
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 400
```

#### 4. Get Specialists
```python
@app.route('/api/specialists', methods=['POST'])
def get_specialists():
    data = request.json
    medicines = data.get('medicines', [])
    
    try:
        recommendations = analyze_and_recommend_specialists(medicines)
        return jsonify({
            'status': 'success',
            'data': recommendations
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 400
```

#### 5. Find Facilities
```python
@app.route('/api/facilities', methods=['POST'])
def get_facilities():
    data = request.json
    lat = data.get('latitude')
    lon = data.get('longitude')
    ftype = data.get('type')
    radius = data.get('radius_km', 5.0)
    
    try:
        facilities = find_nearby_facilities(
            latitude=lat,
            longitude=lon,
            facility_type=ftype,
            radius_km=radius
        )
        return jsonify({
            'status': 'success',
            'data': facilities
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 400
```

---

## 🌐 REST API Integration (FastAPI)

### Basic Setup
```python
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from mediflow import *
import json

app = FastAPI(title="MediFlow API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Endpoints

```python
@app.post("/api/parse")
async def parse_prescription(file: UploadFile = File(...)):
    try:
        parser = DocumentParser()
        result = parser.parse_document(file.filename)
        return {"status": "success", "data": result}
    except Exception as e:
        return {"status": "error", "error": str(e)}

@app.post("/api/check-conflicts")
async def check_conflicts(request_data: dict):
    try:
        detector = ConflictDetector()
        conflicts = detector.detect_conflicts(
            request_data['medicines'],
            request_data.get('patient_id', 'unknown')
        )
        return {
            "status": "success",
            "data": json.loads(conflicts.to_json())
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}

@app.post("/api/timeline")
async def get_timeline(request_data: dict):
    try:
        timeline = build_patient_timeline(
            request_data['medicines'],
            request_data.get('consultations')
        )
        return {"status": "success", "data": timeline}
    except Exception as e:
        return {"status": "error", "error": str(e)}

@app.post("/api/specialists")
async def get_specialists(request_data: dict):
    try:
        recommendations = analyze_and_recommend_specialists(
            request_data['medicines']
        )
        return {"status": "success", "data": recommendations}
    except Exception as e:
        return {"status": "error", "error": str(e)}

@app.post("/api/facilities")
async def get_facilities(request_data: dict):
    try:
        facilities = find_nearby_facilities(
            latitude=request_data['latitude'],
            longitude=request_data['longitude'],
            facility_type=request_data.get('type'),
            radius_km=request_data.get('radius_km', 5.0)
        )
        return {"status": "success", "data": facilities}
    except Exception as e:
        return {"status": "error", "error": str(e)}
```

---

## 📱 Frontend Integration (JavaScript)

### Complete Example
```javascript
// Configuration
const API_BASE = 'http://localhost:5000/api';

// 1. Parse Prescription
async function parsePrescription(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch(`${API_BASE}/parse`, {
        method: 'POST',
        body: formData
    });
    
    return await response.json();
}

// 2. Check Conflicts
async function checkConflicts(medicines) {
    const response = await fetch(`${API_BASE}/check-conflicts`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            medicines: medicines,
            patient_id: 'P001'
        })
    });
    
    return await response.json();
}

// 3. Build Timeline
async function buildTimeline(medicines) {
    const response = await fetch(`${API_BASE}/timeline`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({medicines: medicines})
    });
    
    return await response.json();
}

// 4. Get Specialists
async function getSpecialists(medicines) {
    const response = await fetch(`${API_BASE}/specialists`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({medicines: medicines})
    });
    
    return await response.json();
}

// 5. Find Facilities
async function findFacilities(lat, lon, type = null) {
    const response = await fetch(`${API_BASE}/facilities`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            latitude: lat,
            longitude: lon,
            type: type,
            radius_km: 5.0
        })
    });
    
    return await response.json();
}

// Usage Example
async function processPatient() {
    // 1. Parse prescription
    const file = document.getElementById('prescriptionFile').files[0];
    const parsed = await parsePrescription(file);
    
    const medicines = [parsed.data];
    
    // 2. Check conflicts
    const conflicts = await checkConflicts(medicines);
    console.log('Conflicts:', conflicts);
    
    // 3. Build timeline
    const timeline = await buildTimeline(medicines);
    console.log('Timeline:', timeline);
    
    // 4. Get specialists
    const specialists = await getSpecialists(medicines);
    console.log('Specialists:', specialists);
    
    // 5. Find facilities
    const facilities = await findFacilities(40.7128, -74.0060, 'pharmacy');
    console.log('Facilities:', facilities);
}
```

---

## 🔄 Complete Workflow Example

### Python
```python
from mediflow import *

# Step 1: Parse
parser = DocumentParser()
medicine = parser.parse_to_medicine_object("prescription.jpg")

# Step 2: Check conflicts
detector = ConflictDetector()
conflicts = detector.detect_conflicts([medicine.__dict__])

# Step 3: Build timeline
medicines_list = [medicine.__dict__]
timeline = build_patient_timeline(medicines_list)

# Step 4: Get specialists
specialists = analyze_and_recommend_specialists(medicines_list)

# Step 5: Find facilities
facilities = find_nearby_facilities(40.7128, -74.0060, radius_km=5)

# Export everything
result = {
    "medicine": medicine.to_dict(),
    "conflicts": json.loads(conflicts.to_json()),
    "timeline": timeline,
    "specialists": specialists,
    "facilities": facilities
}

return json.dumps(result)
```

### API Request/Response

**Request**:
```json
{
    "prescription_file": "file.jpg"
}
```

**Response**:
```json
{
    "status": "success",
    "data": {
        "medicine": {
            "medicine_name": "Amoxicillin",
            "dosage": "500mg",
            "frequency": "Three times daily",
            "doctor": "Dr. Smith",
            "date": "2024-01-15",
            "duration": "7 days"
        },
        "conflicts": {
            "has_conflicts": false,
            "risk_score": 0.0,
            "interactions": [],
            "warnings": []
        },
        "timeline": {
            "timeline": [
                {
                    "date": "2024-01-15",
                    "type": "medicine_prescribed",
                    "medicine": "Amoxicillin",
                    "dosage": "500mg",
                    "frequency": "Three times daily",
                    "end_date": "2024-01-22"
                }
            ]
        },
        "specialists": {
            "recommended_specialists": [
                {
                    "specialty": "Infectious Disease",
                    "urgency": "moderate"
                }
            ]
        },
        "facilities": {
            "facilities_found": 3,
            "facilities": [
                {
                    "name": "City Pharmacy",
                    "distance_km": 0.5,
                    "rating": 4.5
                }
            ]
        }
    }
}
```

---

## 🚀 Deployment Checklist

- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Set API key: `export ANTHROPIC_API_KEY="..."`
- [ ] Test locally: `python -c "from mediflow import *"`
- [ ] Run dashboard: `open mediflow_dashboard.html`
- [ ] Deploy backend (Flask/FastAPI)
- [ ] Connect frontend to API
- [ ] Test all features
- [ ] Enable logging
- [ ] Set up error monitoring

---

## 📚 Data Schemas

See main documentation for complete data models.

Key objects:
- `Medicine` - Single prescription
- `Patient` - Patient profile with medications
- `ConflictDetection` - Analysis result
- `DrugInteraction` - Individual interaction
- `TimelineEvent` - Timeline entry
- `Specialist` - Recommended doctor
- `Facility` - Pharmacy/hospital/lab

---

**MediFlow is ready to integrate! 🎉**
