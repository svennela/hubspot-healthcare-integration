# Workflow Design Specs

Step-by-step specifications to build in the HubSpot UI. Referenced from `docs/WORKFLOWS.md`.

---

## WF-01: Lead Nurture After Form Submit

**Hub:** Marketing Hub / Operations Hub

### Enrollment trigger
- Type: Form submission
- Form: e.g. "Contact Us" or "Request Information"

### Actions
1. Set property `lifecyclestage` = `lead`
2. Set property `hs_lead_status` = `NEW`
3. Send email — Follow-up (Day 0)
4. Delay 2 days
5. Send email — Product overview (Day 2)
6. Create task — "Follow up: {contact.firstname}" — Due: 1 business day
7. Delay 3 days
8. Send email — Schedule a call (Day 5)

### Branch
- **If** associated Company exists → notify company owner

### Goal
- Meeting booked or `hs_lead_status` = `CONNECTED`

---

## WF-02: Enrollment → Onboarding

**Hub:** Operations Hub

### Enrollment trigger
- Type: Deal property changed
- Property: `dealstage`
- Value: your portal's enrolled stage ID

### Actions
1. Set contact property `account_status` = `active`
2. Set contact property `lifecyclestage` = `customer`
3. Create Ticket — Subject: "Onboarding: {contact.firstname} {contact.lastname}"
4. Send welcome email
5. Webhook POST to internal integration endpoint:
   ```json
   {
     "contactId": "{{ contact.hs_object_id }}",
     "email": "{{ contact.email }}",
     "dealId": "{{ deal.hs_object_id }}",
     "plan": "{{ deal.plan_type }}"
   }
   ```

### Guard
- Only trigger if `account_status` was not already `active`

---

## WF-03: Renewal Reminder

### Enrollment trigger
- Type: Date-based on `renewal_date`, 30 days before

### Actions
1. Send renewal reminder email
2. Create task for deal owner

Clone for 7-day and 1-day reminders as needed.

---

## WF-04: Inactive User Re-engagement

### Enrollment trigger
- Type: `last_app_login` more than 60 days ago
- Filter: `account_status` = `active`

### Actions
1. Set `engagement_risk` = `at_risk`
2. Enroll in re-engagement email sequence
3. Create outreach task

---

## WF-06: Ticket SLA Escalation

### Enrollment trigger
- Type: Ticket created

### Branch
- **If** `service_tier` = `premium` → set priority HIGH, notify support channel

### Delay
- 4 hours → if still open, escalate

---

## Testing checklist

- [ ] Use test contacts with `+test` email suffix
- [ ] Verify webhook delivery (ngrok → local `webhook_handler.py`)
- [ ] Document internal `dealstage` IDs (portal-specific)
- [ ] Confirm no production emails sent from test portal
