"""
Document Parser module - Extracts medicine information from prescription documents
"""

import base64
import json
import logging
from pathlib import Path
from typing import Dict, Optional, Tuple
import anthropic

from mediflow.config import Config
from mediflow.models import Medicine

logger = logging.getLogger(__name__)


class DocumentParser:
    """
    Parses prescription documents (images/PDFs) using Claude's vision API
    to extract medicine information
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize DocumentParser
        
        Args:
            api_key: Anthropic API key (defaults to config)
        """
        self.api_key = api_key or Config.ANTHROPIC_API_KEY
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY is required")
        
        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.supported_formats = Config.SUPPORTED_FORMATS
        self.max_file_size = Config.MAX_FILE_SIZE_MB * 1024 * 1024
    
    def parse_document(self, document_path: str) -> Dict:
        """
        Parse a prescription document and extract medicine information
        
        Args:
            document_path: Path to prescription image or PDF
            
        Returns:
            Dictionary with extracted medicine data
            
        Raises:
            FileNotFoundError: If document not found
            ValueError: If file format not supported or file too large
        """
        # Validate file
        file_path = Path(document_path)
        self._validate_file(file_path)
        
        # Prepare document for API
        document_data = self._prepare_document(file_path)
        
        # Call Claude Vision API
        extraction_result = self._extract_with_claude(document_data)
        
        # Parse and validate result
        parsed_data = self._parse_response(extraction_result)
        
        logger.info(f"Successfully parsed document: {file_path.name}")
        return parsed_data
    
    def _validate_file(self, file_path: Path) -> None:
        """Validate file exists and meets requirements"""
        if not file_path.exists():
            raise FileNotFoundError(f"Document not found: {file_path}")
        
        if file_path.suffix.lower() not in self.supported_formats:
            raise ValueError(
                f"Unsupported format: {file_path.suffix}. "
                f"Supported: {', '.join(self.supported_formats)}"
            )
        
        file_size = file_path.stat().st_size
        if file_size > self.max_file_size:
            raise ValueError(
                f"File too large: {file_size / 1024 / 1024:.2f}MB. "
                f"Max: {Config.MAX_FILE_SIZE_MB}MB"
            )
    
    def _prepare_document(self, file_path: Path) -> Tuple[str, str]:
        """
        Prepare document for Claude API
        
        Args:
            file_path: Path to document
            
        Returns:
            Tuple of (base64_data, media_type)
        """
        suffix = file_path.suffix.lower()
        
        # Determine media type
        media_type_map = {
            ".pdf": "application/pdf",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".gif": "image/gif",
            ".webp": "image/webp",
        }
        
        media_type = media_type_map.get(suffix, "image/jpeg")
        
        # Read and encode file
        with open(file_path, "rb") as f:
            file_data = f.read()
        
        base64_data = base64.standard_b64encode(file_data).decode("utf-8")
        return base64_data, media_type
    
    def _extract_with_claude(self, document_data: Tuple[str, str]) -> str:
        """
        Call Claude Vision API to extract medicine information
        
        Args:
            document_data: Tuple of (base64_data, media_type)
            
        Returns:
            Raw response from Claude
        """
        base64_data, media_type = document_data
        
        extraction_prompt = """
        Analyze this prescription document and extract the following information in JSON format:
        
        Required fields (extract exactly as shown):
        - medicine_name: (exact name of the medicine/drug)
        - dosage: (e.g., "500mg", "10 units", "1 tablet")
        - frequency: (e.g., "twice daily", "every 8 hours", "once at bedtime")
        - doctor: (prescribing doctor's name)
        - date: (prescription date in YYYY-MM-DD format)
        
        Optional fields (if available):
        - route: (e.g., "oral", "intravenous", "topical")
        - duration: (e.g., "7 days", "2 weeks", "as needed")
        - side_effects: [list of mentioned side effects]
        - notes: (any additional clinical notes)
        
        IMPORTANT:
        1. If any required field cannot be clearly read, set it to null
        2. Return ONLY valid JSON, no additional text
        3. Ensure date is in YYYY-MM-DD format
        4. Be precise with medicine names and dosages
        
        Response format:
        {
            "medicine_name": "...",
            "dosage": "...",
            "frequency": "...",
            "doctor": "...",
            "date": "...",
            "route": "...",
            "duration": "...",
            "side_effects": [...],
            "notes": "..."
        }
        """
        
        try:
            message = self.client.messages.create(
                model=Config.VISION_MODEL,
                max_tokens=2048,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": media_type,
                                    "data": base64_data,
                                },
                            },
                            {
                                "type": "text",
                                "text": extraction_prompt,
                            },
                        ],
                    }
                ],
            )
            
            return message.content[0].text
        
        except anthropic.APIError as e:
            logger.error(f"Claude API error: {str(e)}")
            raise
    
    def _parse_response(self, response: str) -> Dict:
        """
        Parse and validate Claude's response
        
        Args:
            response: Raw response from Claude
            
        Returns:
            Parsed medicine data dictionary
        """
        try:
            # Extract JSON from response (handle markdown code blocks)
            json_str = response.strip()
            if json_str.startswith("```json"):
                json_str = json_str[7:]  # Remove ```json
            if json_str.startswith("```"):
                json_str = json_str[3:]  # Remove ```
            if json_str.endswith("```"):
                json_str = json_str[:-3]  # Remove trailing ```
            
            data = json.loads(json_str.strip())
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Claude response as JSON: {str(e)}")
            raise ValueError(f"Invalid JSON in response: {str(e)}")
        
        # Validate required fields
        required_fields = ["medicine_name", "dosage", "frequency", "doctor", "date"]
        for field in required_fields:
            if field not in data or data[field] is None:
                raise ValueError(f"Missing required field: {field}")
        
        # Clean and normalize data
        parsed = {
            "medicine_name": str(data.get("medicine_name", "")).strip(),
            "dosage": str(data.get("dosage", "")).strip(),
            "frequency": str(data.get("frequency", "")).strip(),
            "doctor": str(data.get("doctor", "")).strip(),
            "date": str(data.get("date", "")).strip(),
            "route": data.get("route"),
            "duration": data.get("duration"),
            "side_effects": data.get("side_effects", []) or [],
            "notes": data.get("notes"),
        }
        
        # Ensure side_effects is a list
        if not isinstance(parsed["side_effects"], list):
            parsed["side_effects"] = []
        
        return parsed
    
    def parse_to_medicine_object(self, document_path: str) -> Medicine:
        """
        Parse document and return Medicine object
        
        Args:
            document_path: Path to prescription document
            
        Returns:
            Medicine object with extracted data
        """
        parsed_data = self.parse_document(document_path)
        return Medicine.from_dict(parsed_data)
