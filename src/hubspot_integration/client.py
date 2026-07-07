"""HubSpot CRM REST API client wrapper."""

from __future__ import annotations

from typing import Any

import requests

from .config import Settings
from .utils import load_example as _load_example

BASE_URL = "https://api.hubapi.com"


class HubSpotClient:
  """Thin wrapper around HubSpot CRM v3 APIs."""

  def __init__(self, settings: Settings):
    self.settings = settings
    self.session = requests.Session()
    self.session.headers.update({
      "Authorization": f"Bearer {settings.access_token}",
      "Content-Type": "application/json",
    })

  def _request(self, method: str, path: str, **kwargs) -> dict[str, Any]:
    url = f"{BASE_URL}{path}"
    response = self.session.request(method, url, timeout=30, **kwargs)
    if response.status_code == 204:
      return {}
    response.raise_for_status()
    return response.json() if response.text else {}

  def upsert_contact_by_email(self, email: str, properties: dict[str, str]) -> dict:
    payload = {
      "inputs": [{
        "idProperty": "email",
        "id": email,
        "properties": properties,
      }]
    }
    return self._request("POST", "/crm/v3/objects/contacts/batch/upsert", json=payload)

  def get_contact_by_email(self, email: str) -> dict | None:
    payload = {
      "filterGroups": [{
        "filters": [{
          "propertyName": "email",
          "operator": "EQ",
          "value": email,
        }]
      }],
      "properties": ["email", "firstname", "lastname", "internal_record_id", "service_tier"],
      "limit": 1,
    }
    result = self._request("POST", "/crm/v3/objects/contacts/search", json=payload)
    results = result.get("results", [])
    return results[0] if results else None

  def create_deal(self, properties: dict[str, str]) -> dict:
    return self._request("POST", "/crm/v3/objects/deals", json={"properties": properties})

  def create_ticket(self, properties: dict[str, str]) -> dict:
    return self._request("POST", "/crm/v3/objects/tickets", json={"properties": properties})

  def create_custom_object(self, object_type: str, properties: dict[str, str]) -> dict:
    return self._request(
      "POST",
      f"/crm/v3/objects/{object_type}",
      json={"properties": properties},
    )

  @staticmethod
  def load_example(name: str) -> dict:
    return _load_example(name)
