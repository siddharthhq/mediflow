"""
MediFlow Backend - Medical Document Processing and Conflict Detection System
"""

__version__ = "1.0.0"
__author__ = "MediFlow Team"

from mediflow.models import Patient, Medicine, ConflictDetection
from mediflow.parser import DocumentParser
from mediflow.detector import ConflictDetector
from mediflow.config import Config

__all__ = [
    "Patient",
    "Medicine",
    "ConflictDetection",
    "DocumentParser",
    "ConflictDetector",
    "Config",
]
