# Authentication & Webhooks

## Private Apps (server-to-server)

**Use when:** Integrating a single HubSpot portal with your internal application.

**Setup:**
1. HubSpot → Settings → Integrations → **Private Apps**
2. Create app; select scopes:
   - `crm.objects.contacts.read/write`
   - `crm.objects.companies.read/write`
   - `crm.objects.deals.read/write`
   - `crm.objects.custom.read/write`
   - `tickets` (if using Service Hub)
3. Copy token → `HUBSPOT_ACCESS_TOKEN` in `.env`

**Usage:**
```http
GET https://api.hubapi.com/crm/v3/objects/contacts?limit=10
Authorization: Bearer pat-na1-...
```

**Best practice:** Use separate Private Apps per integration; rotate tokens on credential changes.

---

## OAuth 2.0 (multi-portal apps)

**Use when:** Building an app installed by multiple HubSpot customers.

**Authorization Code flow:**
```
1. GET https://app.hubspot.com/oauth/authorize
     ?client_id={CLIENT_ID}
     &redirect_uri={REDIRECT_URI}
     &scope=crm.objects.contacts.read crm.objects.contacts.write

2. User approves → redirect with ?code=...

3. POST https://api.hubapi.com/oauth/v1/token
     grant_type=authorization_code
     &code=... &client_id=... &client_secret=... &redirect_uri=...

4. Response: access_token, refresh_token, expires_in

5. Refresh: POST /oauth/v1/token with grant_type=refresh_token
```

Store `refresh_token` securely; refresh before token expiry.

---

## Webhooks

### Subscribe

Via developer app settings or API:
```json
{
  "eventType": "contact.propertyChange",
  "propertyName": "account_status",
  "active": true
}
```

### Common event types

| Event | Typical use |
|-------|-------------|
| `contact.creation` | New lead notification |
| `contact.propertyChange` | Sync status to internal app |
| `deal.propertyChange` | Stage change triggers provisioning |
| `ticket.creation` | Route to support channel |

### Signature verification (v3)

```python
import hashlib
import hmac

def verify_signature(secret: str, method: str, uri: str, body: str, timestamp: str, signature: str) -> bool:
    source = method + uri + body + timestamp
    expected = hmac.new(secret.encode(), source.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)
```

Headers: `X-HubSpot-Signature-v3`, `X-HubSpot-Request-Timestamp`

### Handler pattern

```
POST /webhooks/hubspot
  → verify signature
  → parse events[]; dedupe by eventId
  → return 200 immediately
  → async worker: fetch record, sync to internal API
```

Implementation: `src/hubspot_integration/webhook_handler.py`

---

## Rate limits

HubSpot enforces per-portal rate limits (commonly ~100 requests / 10 seconds on many tiers). On **429**:
- Read `Retry-After` header
- Use exponential backoff
- Prefer batch APIs for bulk operations

---

## Error handling

| HTTP | Action |
|------|--------|
| 401 | Invalid/expired token — refresh OAuth or rotate Private App token |
| 409 | Upsert conflict — fetch existing record and merge |
| 429 | Rate limited — backoff and retry |
| 400 | Validation error — check property names and types |
