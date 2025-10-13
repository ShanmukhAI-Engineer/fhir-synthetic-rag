# HL7 FHIR R4 Guidelines for Patient Resource

## Overview
This document provides key HL7/FHIR guidelines and best practices for Patient resource implementation.
These guidelines are based on FHIR R4 specification and common implementation patterns.

---

## 1. Resource Identity and Metadata

### 1.1 Resource ID
- **id**: Logical identifier for the resource
- Format: alphanumeric string
- Assigned by server, unique within resource type
- Example: `"id": "example-patient-001"`

### 1.2 Meta Element
```json
{
  "meta": {
    "versionId": "1",
    "lastUpdated": "2023-11-15T10:30:00Z",
    "source": "#source-identifier",
    "profile": ["http://hl7.org/fhir/StructureDefinition/Patient"]
  }
}
```

---

## 2. Core Patient Elements

### 2.1 Identifier (0..*) 
**Purpose**: Business identifiers for the patient

**Structure**:
```json
{
  "identifier": [
    {
      "use": "official",
      "type": {
        "coding": [{
          "system": "http://terminology.hl7.org/CodeSystem/v2-0203",
          "code": "MR",
          "display": "Medical Record Number"
        }]
      },
      "system": "http://hospital.example.org/patients",
      "value": "12345",
      "period": {
        "start": "2020-01-01"
      }
    }
  ]
}
```

**Guidelines**:
- At least one identifier SHOULD be provided
- Use appropriate identifier type codes from http://terminology.hl7.org/CodeSystem/v2-0203
- System URI must be unique and authoritative
- Common types: MR (Medical Record), SS (Social Security), DL (Driver's License)

### 2.2 Active (0..1)
**Purpose**: Whether this patient record is in active use

```json
{
  "active": true
}
```

**Guidelines**:
- Default is `true` if not specified
- Set to `false` for duplicate/merged records
- If `false`, use `link` element to point to active record

### 2.3 Name (0..*)
**Purpose**: Patient's name(s)

**Structure**:
```json
{
  "name": [
    {
      "use": "official",
      "family": "Smith",
      "given": ["John", "Robert"],
      "prefix": ["Mr."],
      "suffix": ["Jr."],
      "period": {
        "start": "2000-01-01"
      }
    }
  ]
}
```

**Guidelines**:
- At least one name SHOULD be provided
- Use codes: usual, official, temp, nickname, anonymous, old, maiden
- `family` and `given` are the most commonly used elements
- `text` element can contain full formatted name

### 2.4 Telecom (0..*)
**Purpose**: Contact details

**Structure**:
```json
{
  "telecom": [
    {
      "system": "phone",
      "value": "+1-555-0123",
      "use": "home",
      "rank": 1
    },
    {
      "system": "email",
      "value": "john.smith@example.com",
      "use": "work"
    }
  ]
}
```

**Guidelines**:
- System codes: phone, fax, email, pager, url, sms, other
- Use codes: home, work, temp, old, mobile
- Rank indicates preferred order (1 = highest preference)

### 2.5 Gender (0..1)
**Purpose**: Administrative gender

```json
{
  "gender": "male"
}
```

**Guidelines**:
- Required binding to: male | female | other | unknown
- This is administrative gender, not biological sex or gender identity
- Use extensions for additional gender-related information

### 2.6 Birth Date (0..1)
**Purpose**: Date of birth

```json
{
  "birthDate": "1970-01-15"
}
```

**Guidelines**:
- Format: YYYY, YYYY-MM, or YYYY-MM-DD
- Partial dates allowed when exact date unknown
- Must be in the past

### 2.7 Deceased[x] (0..1)
**Purpose**: Indicates if patient is deceased

**Options**:
```json
{
  "deceasedBoolean": true
}
```
OR
```json
{
  "deceasedDateTime": "2023-10-01T14:30:00Z"
}
```

**Guidelines**:
- Use boolean for unknown date
- Use dateTime when date of death is known
- DateTime must be after birthDate

### 2.8 Address (0..*)
**Purpose**: Patient's address(es)

**Structure**:
```json
{
  "address": [
    {
      "use": "home",
      "type": "both",
      "text": "123 Main St, Springfield, IL 62701, USA",
      "line": ["123 Main St", "Apt 4B"],
      "city": "Springfield",
      "state": "IL",
      "postalCode": "62701",
      "country": "USA",
      "period": {
        "start": "2020-01-01"
      }
    }
  ]
}
```

**Guidelines**:
- Use codes: home, work, temp, old, billing
- Type codes: postal, physical, both
- Include structured elements (line, city, state, postalCode) for processing
- `text` provides human-readable formatted address

### 2.9 Marital Status (0..1)
**Purpose**: Patient's marital/civil status

```json
{
  "maritalStatus": {
    "coding": [{
      "system": "http://terminology.hl7.org/CodeSystem/v3-MaritalStatus",
      "code": "M",
      "display": "Married"
    }]
  }
}
```

**Guidelines**:
- Extensible binding to http://hl7.org/fhir/ValueSet/marital-status
- Common codes: A (Annulled), D (Divorced), M (Married), S (Never Married), W (Widowed)

### 2.10 Multiple Birth[x] (0..1)
**Purpose**: Indicates if patient is part of multiple birth

**Options**:
```json
{
  "multipleBirthBoolean": true
}
```
OR
```json
{
  "multipleBirthInteger": 2
}
```

**Guidelines**:
- Boolean indicates if multiple birth
- Integer indicates birth order (1 = first born, 2 = second, etc.)

### 2.11 Photo (0..*)
**Purpose**: Patient photographs

```json
{
  "photo": [{
    "contentType": "image/jpeg",
    "data": "base64-encoded-data",
    "title": "Patient photograph"
  }]
}
```

**Guidelines**:
- Use for identification purposes
- Consider privacy implications
- Base64 encode image data

### 2.12 Contact (0..*)
**Purpose**: Contact party for patient (emergency contact, next of kin, etc.)

**Structure**:
```json
{
  "contact": [
    {
      "relationship": [{
        "coding": [{
          "system": "http://terminology.hl7.org/CodeSystem/v2-0131",
          "code": "C",
          "display": "Emergency Contact"
        }]
      }],
      "name": {
        "family": "Smith",
        "given": ["Jane"]
      },
      "telecom": [{
        "system": "phone",
        "value": "+1-555-0124",
        "use": "mobile"
      }],
      "address": {
        "use": "home",
        "line": ["456 Oak Ave"],
        "city": "Springfield"
      },
      "gender": "female",
      "organization": {
        "reference": "Organization/example"
      },
      "period": {
        "start": "2020-01-01"
      }
    }
  ]
}
```

**Guidelines**:
- Use for emergency contacts, next of kin, guardians
- Relationship from http://hl7.org/fhir/ValueSet/patient-contactrelationship
- Include at least name and telecom for emergency contacts

### 2.13 Communication (0..*)
**Purpose**: Languages patient can use for communication

```json
{
  "communication": [
    {
      "language": {
        "coding": [{
          "system": "urn:ietf:bcp:47",
          "code": "en-US",
          "display": "English (United States)"
        }]
      },
      "preferred": true
    }
  ]
}
```

**Guidelines**:
- Use BCP-47 language codes (urn:ietf:bcp:47)
- Set preferred = true for primary language
- Important for providing appropriate care

### 2.14 General Practitioner (0..*)
**Purpose**: Patient's primary care provider

```json
{
  "generalPractitioner": [
    {
      "reference": "Practitioner/example-gp-001",
      "display": "Dr. Jane Doe, MD"
    }
  ]
}
```

**Guidelines**:
- Reference to Practitioner, Organization, or PractitionerRole
- Include display for human readability
- Multiple GPs allowed (e.g., for different specialties)

### 2.15 Managing Organization (0..1)
**Purpose**: Organization that is custodian of the patient record

```json
{
  "managingOrganization": {
    "reference": "Organization/example-hospital",
    "display": "Example Hospital"
  }
}
```

**Guidelines**:
- Reference to Organization resource
- Indicates which organization maintains this patient record

### 2.16 Link (0..*)
**Purpose**: Link to another patient resource

```json
{
  "link": [
    {
      "other": {
        "reference": "Patient/example-patient-002"
      },
      "type": "replaced-by"
    }
  ]
}
```

**Guidelines**:
- Type codes: replaced-by, replaces, refer, seealso
- Used for merged records, related persons, etc.
- If active = false, link should point to active record

---

## 3. FHIR Validation Rules

### 3.1 Cardinality
- Elements with 1..* or 1..1 cardinality are REQUIRED
- Patient has no required elements (all are 0..1 or 0..*)
- However, SHALL contain at least one of: identifier, name, telecom, or address

### 3.2 Must Support
- Implementation guides may mark elements as Must Support
- Systems must be capable of processing Must Support elements

### 3.3 Invariants
Key Patient resource invariants:
- **pat-1**: SHALL have contact details OR a link to another patient
- No additional custom invariants on base Patient resource

---

## 4. Best Practices

### 4.1 Minimum Viable Patient
At minimum, a Patient resource SHOULD contain:
```json
{
  "resourceType": "Patient",
  "identifier": [{ "system": "...", "value": "..." }],
  "name": [{ "family": "...", "given": ["..."] }],
  "gender": "...",
  "birthDate": "..."
}
```

### 4.2 Data Quality
- Provide structured data (not just text) where possible
- Use coded values from specified value sets
- Include display text for human readability
- Validate against FHIR schema and profiles

### 4.3 Privacy and Security
- Consider jurisdiction-specific privacy laws (HIPAA, GDPR, etc.)
- Use appropriate security labels in meta.security
- Implement access controls on patient data
- Redact sensitive information when appropriate

### 4.4 Internationalization
- Use appropriate language codes
- Support multiple names for different contexts
- Consider cultural naming conventions
- Use country-specific address formats

---

## 5. Common Profiles

### 5.1 US Core Patient Profile
- Requires: identifier, name, gender
- Must Support: race, ethnicity, birthDate, address, telecom
- Specific identifier requirements (e.g., SSN)

### 5.2 International Patient Summary (IPS)
- Focus on cross-border exchange
- Required elements for international interoperability
- Language and cultural considerations

---

## 6. Example Complete Patient Resource

```json
{
  "resourceType": "Patient",
  "id": "example-patient-complete",
  "meta": {
    "versionId": "1",
    "lastUpdated": "2023-11-15T10:30:00Z",
    "profile": ["http://hl7.org/fhir/StructureDefinition/Patient"]
  },
  "identifier": [
    {
      "use": "official",
      "type": {
        "coding": [{
          "system": "http://terminology.hl7.org/CodeSystem/v2-0203",
          "code": "MR"
        }]
      },
      "system": "http://hospital.example.org/patients",
      "value": "12345"
    }
  ],
  "active": true,
  "name": [
    {
      "use": "official",
      "family": "Smith",
      "given": ["John", "Robert"]
    }
  ],
  "telecom": [
    {
      "system": "phone",
      "value": "+1-555-0123",
      "use": "home"
    },
    {
      "system": "email",
      "value": "john.smith@example.com"
    }
  ],
  "gender": "male",
  "birthDate": "1970-01-15",
  "address": [
    {
      "use": "home",
      "line": ["123 Main St"],
      "city": "Springfield",
      "state": "IL",
      "postalCode": "62701",
      "country": "USA"
    }
  ],
  "maritalStatus": {
    "coding": [{
      "system": "http://terminology.hl7.org/CodeSystem/v3-MaritalStatus",
      "code": "M",
      "display": "Married"
    }]
  },
  "contact": [
    {
      "relationship": [{
        "coding": [{
          "system": "http://terminology.hl7.org/CodeSystem/v2-0131",
          "code": "C"
        }]
      }],
      "name": {
        "family": "Smith",
        "given": ["Jane"]
      },
      "telecom": [{
        "system": "phone",
        "value": "+1-555-0124"
      }]
    }
  ]
}
```

---

## References
- FHIR R4 Patient Resource: http://hl7.org/fhir/R4/patient.html
- FHIR R4 Data Types: http://hl7.org/fhir/R4/datatypes.html
- FHIR Validation: http://hl7.org/fhir/R4/validation.html
