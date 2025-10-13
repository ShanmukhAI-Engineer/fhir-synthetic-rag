"""Tests for FHIR validator."""

import json

import pytest

from src.generation.validator import FHIRValidator


def test_validate_patient_valid():
    """Test validation of valid patient resource."""
    valid_patient = {
        "resourceType": "Patient",
        "id": "test-001",
        "name": [{"family": "Doe", "given": ["John"]}],
        "gender": "male",
        "birthDate": "1980-01-01",
    }
    
    validator = FHIRValidator()
    is_valid, message, patient = validator.validate_patient(json.dumps(valid_patient))
    
    assert is_valid
    assert patient is not None
    assert patient.id == "test-001"


def test_validate_patient_invalid_json():
    """Test validation with invalid JSON."""
    invalid_json = "{ invalid json }"
    
    validator = FHIRValidator()
    is_valid, message, patient = validator.validate_patient(invalid_json)
    
    assert not is_valid
    assert "Invalid JSON" in message
    assert patient is None


def test_validate_patient_missing_resource_type():
    """Test validation with missing resourceType."""
    patient_dict = {
        "id": "test-001",
        "name": [{"family": "Doe", "given": ["John"]}],
    }
    
    validator = FHIRValidator()
    is_valid, message, patient = validator.validate_patient(json.dumps(patient_dict))
    
    assert not is_valid
    assert patient is None


def test_extract_json_from_markdown():
    """Test extracting JSON from markdown code fence."""
    markdown_text = """```json
{
  "resourceType": "Patient",
  "id": "test"
}
```"""
    
    validator = FHIRValidator()
    extracted = validator.extract_json_from_text(markdown_text)
    
    # Should extract the JSON part
    assert "{" in extracted
    assert "Patient" in extracted
    assert "```" not in extracted


def test_extract_json_from_plain_text():
    """Test extracting JSON from plain text."""
    json_text = '{"resourceType": "Patient", "id": "test"}'
    
    validator = FHIRValidator()
    extracted = validator.extract_json_from_text(json_text)
    
    assert extracted == json_text


def test_validate_and_fix():
    """Test validate_and_fix method."""
    # Valid patient wrapped in markdown
    markdown_patient = """```json
{
  "resourceType": "Patient",
  "id": "test-001",
  "name": [{"family": "Doe", "given": ["John"]}],
  "gender": "male"
}
```"""
    
    validator = FHIRValidator()
    is_valid, message, patient = validator.validate_and_fix(markdown_patient)
    
    assert is_valid
    assert patient is not None
