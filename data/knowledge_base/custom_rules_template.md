# Custom Business Rules for FHIR Patient Synthetic Data Generation

## Overview
This template provides a structure for defining custom business rules, constraints, and guidelines
for generating synthetic FHIR Patient resources. Copy this file and customize it with your specific requirements.

---

## 1. Data Quality Rules

### 1.1 Required Fields
Define which fields are mandatory beyond FHIR minimum requirements:
```
- MUST have: identifier, name, gender, birthDate
- SHOULD have: telecom (at least one contact point), address
- MAY have: maritalStatus, communication, generalPractitioner
```

### 1.2 Data Consistency Rules
Rules to ensure data integrity:
```
- If deceased = true, deceasedDateTime must be set and after birthDate
- Active = false should only be used for merged/duplicate records
- Birth date must be in the past
- Contact telecoms must use valid formats (phone, email, etc.)
```

### 1.3 Demographic Constraints
Population-specific rules:
```
- Age distribution: 20% pediatric (0-18), 60% adult (19-64), 20% elderly (65+)
- Gender distribution: 49% male, 49% female, 2% other/unknown
- Marital status: Only applicable for adults (18+)
```

---

## 2. Clinical Rules

### 2.1 Condition-Based Rules
Rules based on clinical conditions mentioned in prompts:

```
DIABETES:
- If patient has diabetes in prompt:
  - Age must be >= 10 years
  - Should generate associated observation resources (glucose levels)
  - May include reference to endocrinologist

HYPERTENSION:
- If patient has hypertension:
  - Age typically >= 30 years
  - Should include blood pressure observations
  - May include reference to cardiologist

PREGNANCY:
- If patient is pregnant:
  - Gender must be "female"
  - Age typically 15-50 years
  - Marital status considerations
```

### 2.2 Multi-Morbidity Rules
```
- Elderly patients (65+) more likely to have multiple conditions
- Common combinations: diabetes + hypertension, COPD + heart disease
```

---

## 3. Identifier Rules

### 3.1 Identifier Systems
Define identifier types and formats:
```
- SSN (US): system = "http://hl7.org/fhir/sid/us-ssn", format = XXX-XX-XXXX
- MRN (Medical Record): system = "http://hospital.example.org/patients", format = alphanumeric
- National ID: system = "urn:oid:2.16.840.1.113883.4.1", format varies by country
```

### 3.2 Identifier Validation
```
- All identifiers must have system and value
- Use = "official" for primary identifiers
- Period may be used to indicate validity timeframe
```

---

## 4. Name Rules

### 4.1 Name Structure
```
- Use "official" for legal name
- May include "nickname" or "maiden" use codes
- Given names: 1-3 names typical
- Family name: required for official names
- Prefixes: Dr., Mr., Mrs., Ms. (use sparingly, clinical context)
- Suffixes: Jr., Sr., III, PhD, MD
```

### 4.2 Cultural Considerations
```
- Western naming: [Prefix] Given Family [Suffix]
- Eastern naming: Family Given (consider order)
- Hispanic naming: paternal and maternal family names
```

---

## 5. Contact Information Rules

### 5.1 Telecom Rules
```
- At least one contact method (phone or email) required
- Phone format: +1-XXX-XXX-XXXX (US), adjust for other countries
- Email format: standard email validation
- Use codes: home, work, mobile, temp
```

### 5.2 Address Rules
```
- Use "home" for primary residence
- Include: line, city, state, postalCode, country
- Consider geographic distribution (urban vs rural)
- State codes: use standard 2-letter abbreviations
```

---

## 6. Relationship Rules

### 6.1 Contact (Next of Kin)
```
- Emergency contact: relationship = "emergency", name + telecom required
- Family members: relationship codes from value set
- Legal guardian: required for minors (< 18 years)
```

### 6.2 General Practitioner
```
- Reference to Practitioner resource
- Should be present for patients with chronic conditions
- Format: Reference(Practitioner/[id])
```

---

## 7. Value Set Preferences

### 7.1 Gender
```
- male: 49%
- female: 49%
- other: 1%
- unknown: 1%
```

### 7.2 Marital Status
```
- Single (S): 30%
- Married (M): 45%
- Divorced (D): 15%
- Widowed (W): 10% (elderly)
```

---

## 8. Data Generation Patterns

### 8.1 Age-Appropriate Data
```
PEDIATRIC (0-18):
- No marital status
- guardian in contact
- Pediatrician as GP

ADULT (19-64):
- Marital status applicable
- Employment considerations
- May have children (contact relationships)

ELDERLY (65+):
- Higher likelihood of chronic conditions
- May have deceased indicator
- Emergency contacts more critical
```

### 8.2 Realistic Variation
```
- Not all fields should be populated (avoid uniform data)
- Some patients may lack email (elderly)
- Some may have multiple addresses (seasonal residents)
- Phone numbers may be home-only, mobile-only, or both
```

---

## 9. Privacy and Synthetic Data Rules

### 9.1 Synthetic Data Requirements
```
- All names must be fictional
- Addresses should be plausible but not real
- Phone numbers use reserved ranges: (555) 0100-0199
- Email domains should be example.com, example.org, etc.
- SSN/identifiers must be clearly synthetic
```

### 9.2 Data Masking
```
- Use faker library for realistic synthetic names
- Generate addresses in valid format but randomized
- Ensure no real patient data leakage
```

---

## 10. Custom Extensions (Optional)

Define any custom extensions specific to your use case:
```
EXAMPLE - Socioeconomic Data:
- Extension URL: http://example.org/fhir/StructureDefinition/socioeconomic-status
- Value: CodeableConcept with custom codes
- Usage: Include for health equity research scenarios

EXAMPLE - Patient Preferences:
- Extension URL: http://example.org/fhir/StructureDefinition/communication-preference
- Value: code (email, phone, text, portal)
- Usage: Include for patient engagement scenarios
```

---

## 11. Special Scenarios

### 11.1 Deceased Patients
```
- Set deceased[x] = true or deceasedDateTime
- Ensure no future appointments/encounters
- May include cause of death extension
```

### 11.2 Newborns
```
- BirthDate very recent (< 1 month)
- May lack some identifiers initially
- Mother reference in link field (RelatedPerson)
```

### 11.3 Merged Records
```
- Active = false
- Link to active record with type = "replaced-by"
```

---

## Usage Instructions

1. Copy this template to a new file (e.g., `my_custom_rules.md`)
2. Fill in your specific requirements in each section
3. Remove sections that don't apply to your use case
4. Add new sections as needed for domain-specific rules
5. Place the file in `data/knowledge_base/` directory
6. Run the ingestion script to add it to the vector store

## References

Add any reference URLs or documentation links:
- FHIR Patient Resource: http://hl7.org/fhir/R4/patient.html
- Value Sets: http://hl7.org/fhir/R4/valueset.html
- Your organization's data dictionary: [URL]
- Clinical guidelines: [URL]
