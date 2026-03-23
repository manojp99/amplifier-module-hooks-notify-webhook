# amplifier-module-hooks-notify-webhook

Webhook transport for [amplifier-bundle-notify](https://github.com/microsoft/amplifier-bundle-notify).

Listens to `notify:turn-complete` and POSTs the payload to a configurable HTTP endpoint — fire-and-forget, never blocks the agent turn.

## How it fits

```
orchestrator:complete
        │
        ▼  (amplifier-bundle-notify)
notify:turn-complete
        │
        ▼  (this module)
POST /your/webhook/endpoint
```

## Installation

Add to your `bundle.md`:

```yaml
includes:
  - bundle: git+https://github.com/microsoft/amplifier-bundle-notify@main

hooks:
  - module: hooks-notify-webhook
    source: git+https://github.com/microsoft/amplifier-module-hooks-notify-webhook@main
    config:
      url: "http://localhost:3001/api/notifications/webhook"
```

## Configuration

| Key | Default | Description |
|-----|---------|-------------|
| `url` | `http://localhost:3001/api/notifications/webhook` | Webhook endpoint to POST to |
| `headers` | `{"Content-Type": "application/json"}` | HTTP headers |
| `timeout` | `5` | Request timeout in seconds |

## Payload

The webhook receives the `notify:turn-complete` payload as-is:

```json
{
  "status":     "success",
  "project":    "/path/to/project",
  "session_id": "f035af9e-...",
  "turn_count": 3,
  "message":    "Ready (3 iterations)"
}
```

## With auth headers

```yaml
    config:
      url: "https://your-app.internal/webhooks/amplifier"
      headers:
        Content-Type: "application/json"
        Authorization: "Bearer ${WEBHOOK_SECRET}"
```

## Why a separate module?

`amplifier-bundle-notify` ships `hooks-notify` (desktop) and `hooks-notify-push` (ntfy.sh). HTTP webhook is the natural third transport — generic enough that any web app can use it, but too policy-heavy (URL, headers, auth) to bake into the notify bundle itself.

See [EXTENDING.md](https://github.com/microsoft/amplifier-bundle-notify/blob/main/docs/EXTENDING.md) in amplifier-bundle-notify for the full extension guide.
