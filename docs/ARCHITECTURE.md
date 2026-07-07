# Integration Architecture

## System context

```mermaid
flowchart TB
    subgraph hubspot [HubSpot CRM]
        Contacts[Contacts]
        Companies[Companies]
        Deals[Deals]
        Tickets[Tickets]
        CustomObj[Custom Objects]
        Workflows[Workflows]
    end

    subgraph channels [Channels]
        Website[Website Forms]
        WebApp[Web Application]
    end

    subgraph internal [Internal Platform]
        API[Application API]
        DB[(Database)]
    end

    subgraph integration [Integration Layer]
        Sync[Sync Service]
        WH[Webhook Handler]
    end

    Website -->|forms| Contacts
    WebApp --> API
    API --> DB

    Sync -->|Private App REST| hubspot
    hubspot -->|Webhooks| WH
    WH --> API
    API --> Sync
    Workflows -->|webhook action| WH
```

---

## Integration patterns

### Pattern A: HubSpot as lead source of truth
- Leads created in HubSpot (forms, campaigns)
- On conversion, webhook provisions record in internal app
- Ongoing state synced back to Contact as summary fields

### Pattern B: Internal app as source of truth
- Records created in app first
- Scheduled batch upsert to HubSpot for visibility
- HubSpot used for marketing and support workflows

### Pattern C: Hybrid (common)
- Leads: HubSpot authoritative
- Active accounts: App authoritative
- Support tickets: HubSpot authoritative
- Detailed records: App authoritative; HubSpot gets summary custom objects

---

## Component responsibilities

| Component | Responsibility |
|-----------|----------------|
| **Private App** | Authenticate integration service to HubSpot API |
| **Sync Service** | Batch upsert; scheduled and event-driven updates |
| **Webhook Handler** | Validate signatures; enqueue events |
| **Worker** | Process queue; call HubSpot + internal APIs |
| **HubSpot Workflows** | Email, tasks, simple property automation |
| **UI Extension** (optional) | Display external app data on CRM records |

---

## Data flow: enrollment example

```
1. Deal stage → Enrolled
2. HubSpot workflow fires webhook
3. Middleware POST /records to internal API
4. Internal API returns internal_record_id
5. Middleware PATCH HubSpot Contact
6. Optional: create custom object record via API
7. Workflow sends welcome email (native)
```

---

## Deployment options

| Option | Pros | Cons |
|--------|------|------|
| AWS Lambda + API Gateway | Serverless, scales | Cold starts |
| FastAPI on ECS/K8s | Full control | Ops overhead |
| Managed PaaS | Fast setup | Less customization |

---

## Observability

- Log: `hubspot_object_id`, `internal_record_id`, `eventId`
- Dead letter queue for failed webhook events
- Alert on HTTP 429 rate limits
- Track sync lag and failed upserts

---

## Security checklist

- [ ] Private App scopes minimized
- [ ] Tokens in secrets manager
- [ ] Webhook signature verification enabled
- [ ] No sensitive clinical data in CRM without compliance approval
- [ ] HTTPS only for webhook endpoints
- [ ] Idempotent handlers (dedupe by `eventId`)
