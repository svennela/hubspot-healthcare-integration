# HubSpot Healthcare Integration Examples

A **learning-oriented reference** for HubSpot CRM integrations in healthcare — covering standard objects, custom objects, workflows, REST APIs, Private Apps, OAuth 2.0, webhooks, and UI extensions.

---

## Overview

This repo demonstrates how to connect HubSpot with internal healthcare applications:

| Integration area | What's covered |
|------------------|----------------|
| **CRM objects** | Contacts, Companies, Deals, Tickets |
| **Custom objects** | App-synced records (e.g. lab summaries) |
| **Workflows** | Automation design specs |
| **REST APIs** | Python client with upsert, search, create |
| **Private Apps** | Server-to-server authentication |
| **OAuth 2.0** | Multi-portal authorization flow |
| **Webhooks** | Signature verification and event routing |
| **UI Extensions** | Patterns for CRM sidebar cards |

Start with [`docs/LEARNING_GUIDE.md`](docs/LEARNING_GUIDE.md) for a structured learning path.

---

## Architecture

```
Internal App / Website
        │
        ├── Forms → HubSpot (native)
        │
        └── Integration Service
                ├── Private App → HubSpot REST API
                └── Webhooks ← HubSpot event notifications
```

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for detailed patterns.

---

## Repo layout

```
hubspot-healthcare-integration/
├── README.md
├── docs/
│   ├── LEARNING_GUIDE.md       ← start here
│   ├── CRM_DATA_MODEL.md
│   ├── AUTH_AND_WEBHOOKS.md
│   ├── WORKFLOWS.md
│   └── ARCHITECTURE.md
├── examples/                   # Sample CRM payloads
├── src/hubspot_integration/    # Python API client + webhook handler
└── workflows/                  # Workflow design specs
```

---

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp config/example.env .env

# Dry-run: print sample upsert payload
PYTHONPATH=src python -m hubspot_integration.sync_contact --dry-run

# Upsert contact (requires HUBSPOT_ACCESS_TOKEN in .env)
PYTHONPATH=src python -m hubspot_integration.sync_contact --email member@example.com

# Local webhook receiver
PYTHONPATH=src python -m hubspot_integration.webhook_handler
```

---

## Security notes

- Sample data is synthetic — no real PHI
- Do not store clinical data in HubSpot without compliance review (BAA, minimum necessary)
- Use least-privilege Private App scopes
- Verify webhook signatures in production
- Store tokens in a secrets manager, not in source control

---

## References

- [HubSpot Developer Docs](https://developers.hubspot.com/)
- [HubSpot CRM Platform](https://www.hubspot.com/)

## Related projects

- [pcc-data-relay-processor](https://github.com/svennela/pcc-data-relay-processor)
- [healthcare-interop-examples](https://github.com/svennela/healthcare-interop-examples)
