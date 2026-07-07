#!/usr/bin/env python3
"""Sync a member contact to HubSpot from example payload or CLI args."""

from __future__ import annotations

import argparse
import json
import sys

from hubspot_integration.utils import load_example


def main() -> None:
  parser = argparse.ArgumentParser(description="Upsert HubSpot contact (member)")
  parser.add_argument("--email", default="jane.doe@example.com")
  parser.add_argument("--dry-run", action="store_true", help="Print payload only")
  args = parser.parse_args()

  example = load_example("contact-member.json")
  properties = example.get("properties", example)
  properties["email"] = args.email

  if args.dry_run:
    print("=== DRY RUN — would upsert contact ===")
    print(json.dumps({"idProperty": "email", "id": args.email, "properties": properties}, indent=2))
    return

  from hubspot_integration.client import HubSpotClient
  from hubspot_integration.config import Settings

  try:
    settings = Settings.from_env()
  except ValueError as e:
    print(f"Config error: {e}", file=sys.stderr)
    sys.exit(1)

  client = HubSpotClient(settings)
  result = client.upsert_contact_by_email(args.email, properties)
  print("Upsert result:")
  print(json.dumps(result, indent=2))


if __name__ == "__main__":
  main()
