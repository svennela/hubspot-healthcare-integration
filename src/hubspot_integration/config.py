"""HubSpot API configuration."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    access_token: str
    portal_id: str | None = None
    webhook_secret: str | None = None
    webhook_port: int = 5001

    @classmethod
    def from_env(cls) -> Settings:
        load_dotenv()
        token = os.environ.get("HUBSPOT_ACCESS_TOKEN", "")
        if not token:
            raise ValueError("HUBSPOT_ACCESS_TOKEN not set in .env")
        return cls(
            access_token=token,
            portal_id=os.getenv("HUBSPOT_PORTAL_ID"),
            webhook_secret=os.getenv("HUBSPOT_CLIENT_SECRET_FOR_WEBHOOKS"),
            webhook_port=int(os.getenv("WEBHOOK_PORT", "5001")),
        )
