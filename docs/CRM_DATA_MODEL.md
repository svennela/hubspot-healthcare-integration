# CRM Data Model — Healthcare Integrations

HubSpot standard and custom objects for connecting CRM with healthcare applications.

---

## Object relationship diagram

```
Company (Partner / Organization)
  │
  ├── Contacts (Patients / Members / Leads)
  │                                      │
  └── Deals (Org-level agreements)       │
                                         ▼
                              Deals (Individual enrollments)
                                         │
                    ┌────────────────────┼────────────────────┐
                    ▼                    ▼                    ▼
              Tickets (Support)   Custom: records      Custom: events
```

---

## Contacts

| Property | Type | Example | Notes |
|----------|------|---------|-------|
| `email` | string | member@example.com | Common upsert key |
| `firstname`, `lastname` | string | Jane Doe | |
| `lifecyclestage` | enum | subscriber, lead, customer | HubSpot native |
| `internal_record_id` | string | REC-8f3a2b | Opaque ID from internal app |
| `account_status` | enum | active, paused, cancelled | Custom |
| `service_tier` | enum | standard, premium | Custom |
| `preferred_location` | string | Sacramento | Custom |
| `last_app_login` | date | 2026-06-01 | Synced from app |
| `last_sync_date` | date | 2026-05-28 | Last integration sync |

**Integration note:** Avoid storing clinical data (diagnoses, lab values, medications) in CRM properties unless compliance requirements explicitly allow it.

---

## Companies

| Property | Type | Example |
|----------|------|---------|
| `name` | string | Acme Health Partners |
| `domain` | string | acme.com |
| `organization_type` | enum | partner, clinic, vendor |
| `enrolled_count` | number | 450 |
| `agreement_start_date` | date | 2026-01-01 |

**Associations:**
- Company → Contact
- Company → Deal

---

## Deals

### Example pipeline: Enrollment

| Stage | Meaning |
|-------|---------|
| New Lead | Initial interest |
| Qualified | Qualified opportunity |
| Enrolled | Active enrollment |
| Active | In program |
| Renewal Pending | Approaching renewal |
| Closed | Ended |

| Property | Type | Example |
|----------|------|---------|
| `dealname` | string | Jane Doe — Premium Plan |
| `amount` | number | 299.00 |
| `closedate` | date | 2026-06-15 |
| `plan_type` | enum | annual_premium |
| `internal_subscription_id` | string | SUB-abc123 |

---

## Tickets (Service Hub)

| Property | Type | Example |
|----------|------|---------|
| `subject` | string | Cannot schedule appointment |
| `hs_pipeline_stage` | enum | new, waiting, closed |
| `hs_ticket_priority` | enum | HIGH, MEDIUM, LOW |
| `ticket_category` | enum | billing, scheduling, technical, general |

**Association:** Ticket → Contact

---

## Custom Objects

### Example: `service_records` (summary data)

| Property | Type | Example |
|----------|------|---------|
| `record_type` | string | lab_panel |
| `completed_date` | date | 2026-05-28 |
| `status` | enum | completed, pending, flagged |
| `internal_record_id` | string | REC-xyz (link to app) |
| `reviewed` | bool | true |

> Keep detailed clinical values in the internal application; store summaries or status flags in HubSpot when needed for operations.

### Example: `assessments`

| Property | Type | Example |
|----------|------|---------|
| `assessment_type` | string | health_risk_score |
| `completed_date` | date | 2026-06-01 |
| `score_band` | enum | low, moderate, elevated |
| `internal_assessment_id` | string | ASM-123 |

### Associations

```
Contact ←→ service_records   (many)
Contact ←→ assessments       (many)
Deal    ←→ Contact           (enrollment)
```

---

## API examples

See `examples/` for JSON payloads and `src/hubspot_integration/client.py` for Python.

```http
POST /crm/v3/objects/contacts/batch/upsert
Content-Type: application/json

{
  "inputs": [{
    "idProperty": "email",
    "id": "member@example.com",
    "properties": {
      "firstname": "Jane",
      "internal_record_id": "REC-8f3a2b",
      "service_tier": "premium"
    }
  }]
}
```

---

## Sync strategies

| Direction | Method | Frequency |
|-----------|--------|-----------|
| App → HubSpot | REST batch upsert | Nightly + event-driven |
| HubSpot → App | Webhooks | Real-time |
| Forms → HubSpot | Native | Real-time |
| Record completion → HubSpot | App → API → Custom Object | Real-time |
