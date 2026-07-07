# HubSpot Healthcare Integration — Learning Guide

A structured learning path for **HubSpot CRM integrations** in healthcare settings — standard objects, custom objects, workflows, REST APIs, Private Apps, OAuth 2.0, webhooks, and UI extensions.

---

## What you'll learn

| Topic | Document | Hands-on |
|-------|----------|----------|
| CRM data model | [`CRM_DATA_MODEL.md`](CRM_DATA_MODEL.md) | `examples/*.json` |
| REST APIs | [`AUTH_AND_WEBHOOKS.md`](AUTH_AND_WEBHOOKS.md) | `src/hubspot_integration/client.py` |
| Private Apps & OAuth | [`AUTH_AND_WEBHOOKS.md`](AUTH_AND_WEBHOOKS.md) | `config/example.env` |
| Webhooks | [`AUTH_AND_WEBHOOKS.md`](AUTH_AND_WEBHOOKS.md) | `webhook_handler.py` |
| Workflows | [`WORKFLOWS.md`](WORKFLOWS.md) | `workflows/WORKFLOW_DESIGNS.md` |
| Architecture patterns | [`ARCHITECTURE.md`](ARCHITECTURE.md) | — |

---

## Recommended learning order

### 1. CRM fundamentals
- Understand **Contacts, Companies, Deals, Tickets** and when to use each
- Read `docs/CRM_DATA_MODEL.md`
- Review JSON examples in `examples/`

### 2. Authentication
- **Private App** — single-portal, server-to-server (start here)
- **OAuth 2.0** — multi-portal / marketplace apps
- Read `docs/AUTH_AND_WEBHOOKS.md` § Private Apps and OAuth

### 3. REST API practice
```bash
pip install -r requirements.txt
cp config/example.env .env
# Add HUBSPOT_ACCESS_TOKEN from a developer/test portal

PYTHONPATH=src python -m hubspot_integration.sync_contact --dry-run
PYTHONPATH=src python -m hubspot_integration.sync_contact --email you@example.com
```

### 4. Webhooks
- Subscribe to `contact.propertyChange` or `deal.propertyChange`
- Run local receiver: `PYTHONPATH=src python -m hubspot_integration.webhook_handler`
- Expose via ngrok for HubSpot delivery testing

### 5. Workflows
- Study workflow patterns in `docs/WORKFLOWS.md`
- Build one workflow in a test portal using `workflows/WORKFLOW_DESIGNS.md`

### 6. Custom objects
- Define schema in HubSpot Settings → Data Management → Objects
- Practice create via API using `examples/custom-object-lab-result.json`

### 7. UI Extensions (optional)
- [HubSpot UI Extensions docs](https://developers.hubspot.com/docs/platform/ui-extensions/overview)
- Pattern: CRM card fetches external API using a contact's `internal_record_id`

---

## Key concepts

### CRM vs clinical systems
HubSpot is typically used for **relationship, sales, and service operations** — not as a clinical record. In healthcare integrations, sync **operational identifiers and summary flags** rather than clinical details unless compliance (e.g. BAA) explicitly allows it.

### Upsert pattern
Use `POST /crm/v3/objects/contacts/batch/upsert` with `idProperty: email` or a custom unique ID to avoid duplicates during sync.

### Webhook handler pattern
```
Receive POST → verify signature → enqueue eventId → return 200
→ worker processes async → call HubSpot API + internal API
```

### When to use workflows vs code

| Use HubSpot workflow | Use custom code |
|---------------------|---------------|
| Email sequences | Complex API orchestration |
| Property updates | Batch sync (10k+ records) |
| Task creation | Data transformation |
| Simple branching | Idempotent event processing |

---

## Healthcare integration notes

- Use opaque `internal_record_id` on Contacts to link CRM ↔ internal app
- Prefer summary custom objects (e.g. `status: completed`) over raw clinical values in CRM
- Verify webhook signatures (`X-HubSpot-Signature-v3`)
- Scope Private Apps to minimum required permissions
- Implement rate-limit backoff (429 responses)

---

## External references

- [HubSpot Developer Docs](https://developers.hubspot.com/)
- [CRM API Overview](https://developers.hubspot.com/docs/api/crm/understanding-the-crm)
- [Private Apps](https://developers.hubspot.com/docs/apps/legacy-apps/private-apps/overview)
- [Webhooks](https://developers.hubspot.com/docs/api/webhooks)
- [Custom Objects](https://developers.hubspot.com/docs/api/crm/crm-custom-objects)

---

## Related repos

- [pcc-data-relay-processor](https://github.com/svennela/pcc-data-relay-processor) — SQL clinical data extract
- [healthcare-interop-examples](https://github.com/svennela/healthcare-interop-examples) — HL7/FHIR interoperability
