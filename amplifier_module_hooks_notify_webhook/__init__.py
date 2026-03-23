"""Amplifier hook module — webhook transport for amplifier-bundle-notify.

Listens to ``notify:turn-complete`` (emitted by amplifier-bundle-notify after
each agent turn) and POSTs the payload to a configurable HTTP endpoint.

Usage in bundle.md::

    hooks:
      - module: hooks-notify-webhook
        source: git+https://github.com/microsoft/amplifier-module-hooks-notify-webhook@main
        config:
          url: "http://localhost:3001/api/notifications/webhook"
          # Optional — add auth headers, custom fields, etc.
          # headers:
          #   Authorization: "Bearer ${WEBHOOK_SECRET}"
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class Config:
    """Hook configuration."""

    url: str = "http://localhost:3001/api/notifications/webhook"
    headers: dict[str, str] = field(
        default_factory=lambda: {"Content-Type": "application/json"}
    )
    timeout: int = 5  # seconds — never block the agent turn for long


class WebhookNotifyHook:
    """Fire-and-forget HTTP POST on every notify:turn-complete event."""

    def __init__(self, config: Config) -> None:
        self.config = config

    async def __call__(self, event: str, data: dict[str, Any]) -> Any:
        """Handle notify:turn-complete — POST to webhook, swallow all errors."""
        import aiohttp
        from amplifier_core.models import HookResult

        payload = {
            "status": data.get("status"),
            "project": data.get("project"),
            "session_id": data.get("session_id"),
            "turn_count": data.get("turn_count"),
            "message": data.get("message"),
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.config.url,
                    json=payload,
                    headers=self.config.headers,
                    timeout=aiohttp.ClientTimeout(total=self.config.timeout),
                ) as resp:
                    logger.debug(
                        "hooks-notify-webhook: POST %s → %s",
                        self.config.url,
                        resp.status,
                    )
        except Exception as exc:  # noqa: BLE001
            # Fire-and-forget — a failed webhook must never interrupt the agent.
            logger.debug("hooks-notify-webhook: POST failed (ignored): %s", exc)

        return HookResult(action="continue")


async def mount(
    coordinator: Any, config: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Register the webhook hook with the coordinator."""
    cfg = Config(**(config or {}))
    hook = WebhookNotifyHook(cfg)

    coordinator.hooks.register(
        "notify:turn-complete",
        hook,
        priority=100,
        name="hooks-notify-webhook",
    )

    logger.info("hooks-notify-webhook mounted: posting to %s", cfg.url)
    return {
        "name": "hooks-notify-webhook",
        "version": "0.1.0",
        "listens_to": ["notify:turn-complete"],
        "webhook_url": cfg.url,
    }
