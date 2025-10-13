#!/usr/bin/env python3
"""
Script to fetch FHIR specifications from hl7.org/fhir/

This script downloads official FHIR R4 specifications for Patient resource
and related value sets, code systems, and data types.
"""

import json
import os
from pathlib import Path
from typing import Dict, List

import requests
from bs4 import BeautifulSoup
from tqdm import tqdm

# FHIR R4 base URL
FHIR_BASE_URL = "http://hl7.org/fhir/R4"

# Resources and pages to fetch
FHIR_RESOURCES = {
    "patient": f"{FHIR_BASE_URL}/patient.html",
    "patient_definitions": f"{FHIR_BASE_URL}/patient-definitions.html",
    "patient_examples": f"{FHIR_BASE_URL}/patient-examples.html",
}

# Value sets and code systems
FHIR_TERMINOLOGIES = {
    "administrative-gender": f"{FHIR_BASE_URL}/valueset-administrative-gender.html",
    "marital-status": f"{FHIR_BASE_URL}/valueset-marital-status.html",
    "contact-point-system": f"{FHIR_BASE_URL}/valueset-contact-point-system.html",
    "contact-point-use": f"{FHIR_BASE_URL}/valueset-contact-point-use.html",
    "name-use": f"{FHIR_BASE_URL}/valueset-name-use.html",
    "address-use": f"{FHIR_BASE_URL}/valueset-address-use.html",
    "address-type": f"{FHIR_BASE_URL}/valueset-address-type.html",
    "identifier-use": f"{FHIR_BASE_URL}/valueset-identifier-use.html",
    "languages": f"{FHIR_BASE_URL}/valueset-languages.html",
}

# Data types
FHIR_DATATYPES = {
    "humanname": f"{FHIR_BASE_URL}/datatypes.html#HumanName",
    "address": f"{FHIR_BASE_URL}/datatypes.html#Address",
    "contactpoint": f"{FHIR_BASE_URL}/datatypes.html#ContactPoint",
    "identifier": f"{FHIR_BASE_URL}/datatypes.html#Identifier",
}


def fetch_html_content(url: str) -> str:
    """Fetch HTML content from a URL."""
    print(f"Fetching: {url}")
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"Error fetching {url}: {e}")
        return ""


def extract_text_from_html(html: str) -> str:
    """Extract readable text from HTML."""
    soup = BeautifulSoup(html, "html.parser")
    
    # Remove script and style elements
    for script in soup(["script", "style", "nav", "header", "footer"]):
        script.decompose()
    
    # Get text
    text = soup.get_text()
    
    # Clean up whitespace
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text = "\n".join(chunk for chunk in chunks if chunk)
    
    return text


def fetch_json_schema(resource_type: str) -> Dict:
    """Fetch JSON schema for a FHIR resource."""
    schema_url = f"{FHIR_BASE_URL}/{resource_type.lower()}.schema.json"
    print(f"Fetching JSON schema: {schema_url}")
    try:
        response = requests.get(schema_url, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Error fetching schema {schema_url}: {e}")
        return {}


def save_content(content: str, filename: str, output_dir: Path) -> None:
    """Save content to a file."""
    output_path = output_dir / filename
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Saved: {output_path}")


def fetch_fhir_specs(output_dir: str = "data/knowledge_base/fhir_specs") -> None:
    """Main function to fetch FHIR specifications."""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    print("=" * 80)
    print("FHIR R4 Specification Fetcher")
    print("=" * 80)
    
    # Fetch Patient resource documentation
    print("\n📄 Fetching Patient Resource Documentation...")
    for name, url in tqdm(FHIR_RESOURCES.items(), desc="Resources"):
        html = fetch_html_content(url)
        if html:
            text = extract_text_from_html(html)
            save_content(text, f"patient_{name}.txt", output_path)
    
    # Fetch Patient JSON schema
    print("\n📋 Fetching Patient JSON Schema...")
    schema = fetch_json_schema("Patient")
    if schema:
        schema_str = json.dumps(schema, indent=2)
        save_content(schema_str, "patient_schema.json", output_path)
    
    # Fetch value sets and terminologies
    print("\n🏷️  Fetching Value Sets and Terminologies...")
    for name, url in tqdm(FHIR_TERMINOLOGIES.items(), desc="Terminologies"):
        html = fetch_html_content(url)
        if html:
            text = extract_text_from_html(html)
            save_content(text, f"valueset_{name}.txt", output_path)
    
    # Fetch data types
    print("\n🔤 Fetching Data Types...")
    datatypes_html = fetch_html_content(f"{FHIR_BASE_URL}/datatypes.html")
    if datatypes_html:
        text = extract_text_from_html(datatypes_html)
        save_content(text, "datatypes.txt", output_path)
    
    # Create summary document
    print("\n📝 Creating Summary Document...")
    summary = f"""# FHIR R4 Patient Resource Specifications

This directory contains FHIR R4 specifications fetched from {FHIR_BASE_URL}

## Contents

### Patient Resource Documentation
- patient_patient.txt: Main Patient resource documentation
- patient_patient_definitions.txt: Detailed field definitions
- patient_patient_examples.txt: Example Patient resources
- patient_schema.json: JSON schema for Patient resource

### Value Sets and Terminologies
{chr(10).join(f'- valueset_{name}.txt: {name} value set' for name in FHIR_TERMINOLOGIES.keys())}

### Data Types
- datatypes.txt: Core FHIR data types (HumanName, Address, ContactPoint, etc.)

## Usage

These specifications are used as knowledge base for the RAG system to:
1. Understand valid FHIR Patient resource structure
2. Validate field requirements and cardinality
3. Ensure correct value set usage
4. Generate compliant synthetic patient data

## Update

To refresh these specifications, run:
```bash
python scripts/fetch_fhir_specs.py
```

Last updated: Generated automatically
"""
    save_content(summary, "README.md", output_path)
    
    print("\n✅ FHIR specifications fetched successfully!")
    print(f"📁 Output directory: {output_path.absolute()}")


if __name__ == "__main__":
    fetch_fhir_specs()
