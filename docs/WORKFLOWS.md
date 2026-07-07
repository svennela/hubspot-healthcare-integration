# Workflows & Automation

Workflow design patterns for HubSpot — implement in the **HubSpot Workflow tool** (Operations Hub / Marketing Hub depending on trigger type).

Step-by-step specs: [`workflows/WORKFLOW_DESIGNS.md`](../workflows/WORKFLOW_DESIGNS.md)

---

## Design principles

1. **HubSpot workflows** — emails, tasks, property updates, internal notifications
2. **Webhooks / custom code** — cross-system logic, API calls, complex transforms
3. **Single source of truth** — decide whether HubSpot or internal app owns each data field
4. **Test in a sandbox portal** before enabling on production records

---

## Workflow catalog

### WF-01: Lead Nurture After Form Submit

| | |
|---|---|
| **Trigger** | Form submission |
| **Actions** | Set `lifecyclestage` = lead; enroll in email sequence; create follow-up task |
| **Branch** | If associated Company exists → notify account owner |

### WF-02: Enrollment → Onboarding

| | |
|---|---|
| **Trigger** | Deal stage changes to **Enrolled** |
| **Actions** | Update Contact status; create onboarding Ticket; send welcome email |
| **Webhook** | POST to internal API with `contactId`, `email`, `dealId` |

### WF-03: Renewal Reminder

| | |
|---|---|
| **Trigger** | Date-based: `renewal_date` minus 30 days |
| **Actions** | Send reminder email; create task for account owner |

### WF-04: Re-engagement (Inactive User)

| | |
|---|---|
| **Trigger** | `last_app_login` older than 60 days AND `account_status` = active |
| **Actions** | Add tag; enroll in re-engagement emails; create outreach task |

### WF-05: External Record Synced

| | |
|---|---|
| **Trigger** | App calls HubSpot API to create custom object record |
| **Follow-up** | Workflow on custom object created → notification email or task |

### WF-06: Support Ticket SLA

| | |
|---|---|
| **Trigger** | Ticket created |
| **Actions** | Route by priority/tier; escalate if not closed within SLA window |

---

## Workflow vs custom code

| Scenario | Use workflow | Use code (API/webhook) |
|----------|--------------|------------------------|
| Send email sequence | ✅ | |
| Update CRM property | ✅ | |
| Simple if/then branching | ✅ | |
| Call internal API with auth | | ✅ |
| Complex data transformation | | ✅ |
| Batch sync large datasets | | ✅ |
| Idempotent event processing | | ✅ |

---

## Enrollment sync flow

```
Deal stage → Enrolled
    │
    ├── Workflow: update Contact, create Ticket, send email
    │
    └── Webhook POST → internal API
            │
            └── Returns internal_record_id → PATCH Contact via API
```

---

## Metrics

| Metric | Source |
|--------|--------|
| Lead → enrolled conversion | Deals pipeline |
| Time to onboard | Ticket resolution time |
| Renewal rate | Deal stage reports |
| Email performance | Marketing reports |
| Webhook failures | Integration service logs |
