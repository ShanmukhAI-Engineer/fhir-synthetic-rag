"""FHIR resource validation."""

import json
from typing import Tuple

from fhir.resources.patient import Patient
from pydantic import ValidationError
from rich.console import Console

console = Console()


class FHIRValidator:
    """Validate FHIR resources."""

    @staticmethod
    def validate_patient(patient_json: str) -> Tuple[bool, str, Patient | None]:
        """Validate a FHIR Patient resource.

        Args:
            patient_json: Patient resource as JSON string

        Returns:
            Tuple of (is_valid, message, patient_object or None)
        """
        try:
            # Parse JSON
            try:
                patient_dict = json.loads(patient_json)
            except json.JSONDecodeError as e:
                return False, f"Invalid JSON: {str(e)}", None

            # Validate with fhir.resources
            try:
                patient = Patient(**patient_dict)
                console.print("[green]✓ FHIR validation passed[/green]")
                return True, "Valid FHIR Patient resource", patient
            except ValidationError as e:
                error_msg = f"FHIR validation failed:\n{str(e)}"
                console.print(f"[red]✗ {error_msg}[/red]")
                return False, error_msg, None

        except Exception as e:
            return False, f"Unexpected validation error: {str(e)}", None

    @staticmethod
    def extract_json_from_text(text: str) -> str:
        """Extract JSON from text that might contain markdown or other content.

        Args:
            text: Text potentially containing JSON

        Returns:
            Extracted JSON string
        """
        text = text.strip()
        
        # Remove markdown code fences
        if text.startswith("```"):
            lines = text.split("\n")
            # Remove first line (```json or ```)
            lines = lines[1:]
            # Remove last line if it's ```
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            text = "\n".join(lines)
        
        # Find JSON object boundaries
        start = text.find("{")
        end = text.rfind("}") + 1
        
        if start >= 0 and end > start:
            return text[start:end]
        
        return text

    @staticmethod
    def validate_and_fix(patient_json: str) -> Tuple[bool, str, Patient | None]:
        """Validate and attempt to fix common issues.

        Args:
            patient_json: Patient resource as JSON string

        Returns:
            Tuple of (is_valid, message, patient_object or None)
        """
        # Extract JSON if wrapped in markdown
        cleaned_json = FHIRValidator.extract_json_from_text(patient_json)
        
        # Try validation
        is_valid, message, patient = FHIRValidator.validate_patient(cleaned_json)
        
        if is_valid:
            return True, message, patient
        
        # Attempt basic fixes
        try:
            data = json.loads(cleaned_json)
            
            # Ensure resourceType is set
            if "resourceType" not in data:
                data["resourceType"] = "Patient"
                console.print("[yellow]  Fixed: Added missing resourceType[/yellow]")
            
            # Try again
            fixed_json = json.dumps(data)
            return FHIRValidator.validate_patient(fixed_json)
            
        except Exception:
            return False, message, None
