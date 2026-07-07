#!/usr/bin/env python3
"""
Local HubSpot webhook receiver (development).

Verifies X-HubSpot-Signature-v3 when HUBSPOT_CLIENT_SECRET_FOR_WEBHOOKS is set.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
from typing import Any

from flask import Flask, request

from hubspot_integration.config import Settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)


def verify_signature_v3(secret: str, method: str, uri: str, body: str, timestamp: str, signature: str) -> bool:
  source = method + uri + body + timestamp
  expected = hmac.new(secret.encode(), source.encode(), hashlib.sha256).hexdigest()
  return hmac.compare_digest(expected, signature)


def process_event(event: dict[str, Any]) -> None:
  """Route HubSpot webhook events — extend for your internal API."""
  event_id = event.get("eventId")
  sub_type = event.get("subscriptionType")
  object_id = event.get("objectId")
  prop = event.get("propertyName")
  prop_value = event.get("propertyValue")

  logger.info(
    "Event %s: %s objectId=%s property=%s value=%s",
    event_id, sub_type, object_id, prop, prop_value,
  )

  if sub_type == "contact.propertyChange" and prop == "account_status":
    logger.info("→ Would sync account_status=%s to internal API for contact %s", prop_value, object_id)

  if sub_type == "deal.propertyChange" and prop == "dealstage":
    logger.info("→ Would check enrollment stage and provision member for deal %s", object_id)


@app.route("/webhooks/hubspot", methods=["POST"])
def hubspot_webhook() -> tuple[str, int]:
  body = request.get_data(as_text=True)

  try:
    settings = Settings.from_env()
  except ValueError:
    settings = None

  if settings and settings.webhook_secret:
    signature = request.headers.get("X-HubSpot-Signature-v3", "")
    timestamp = request.headers.get("X-HubSpot-Request-Timestamp", "")
    uri = request.path
    if not verify_signature_v3(settings.webhook_secret, request.method, uri, body, timestamp, signature):
      logger.warning("Invalid webhook signature")
      return "invalid signature", 401

  events = request.get_json(silent=True) or []
  if isinstance(events, dict):
    events = [events]

  for event in events:
    if event.get("eventId"):
      process_event(event)

  return "ok", 200


@app.route("/health", methods=["GET"])
def health() -> tuple[str, int]:
  return "ok", 200


def main() -> None:
  settings = Settings.from_env()
  app.run(host="0.0.0.0", port=settings.webhook_port, debug=True)


if __name__ == "__main__":
  main()
