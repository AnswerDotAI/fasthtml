---
title: Proxy
description: Streaming HTTP responses, bidirectional WebSocket forwarding, and prefix proxy routes
module: fasthtml.proxy
---

Register proxy handlers with Starlette `Route` and `WebSocketRoute`, or build them with `proxy_routes`. FastHTML normal route injection parses request bodies before calling handlers; raw Starlette routes leave JSON, multipart, and binary bodies unread for streaming upstream.

Import proxy helpers explicitly from `fasthtml.proxy` rather than `fasthtml.common`.

```python
from fasthtml.proxy import proxy_headers, proxy_routes

app = FastHTML()
app.router.routes += proxy_routes(
    '/upstream', 'http://127.0.0.1:8000',
    headers=lambda r: proxy_headers(r.headers, exclude=('authorization',), set={'x-user': r.session.get('auth')}),
    ws=True,
)
```

## Prefix routes

`proxy_routes` builds Starlette routes for a URL prefix, redirecting bare `/prefix` to `/prefix/` with status 307 (preserving query strings), quoting forwarded paths, and optionally adding a matching `WebSocketRoute`. Register these routes after any application routes that take precedence, and perform access checks in `before` or custom handlers.

{{< doc proxy_routes >}}

## Streaming HTTP responses

`ProxyResponse` streams request and response bodies without decoding them. It reuses a per-event-loop pooled `httpx2.AsyncClient` with cookie persistence disabled so upstream `Set-Cookie` headers do not leak across callers. Connection attempts time out after 10 seconds; transfers have no timeout.

{{< doc ProxyResponse >}}

## Header filtering

`proxy_headers` removes hop-by-hop headers, connection-nominated headers, and names in `exclude` or `set`, then appends non-None entries from `set`. Repeated end-to-end values stay separate with lowercase names.

{{< doc proxy_headers >}}

## WebSocket forwarding

`proxy_websocket` connects upstream before accepting the caller. Upstream HTTP 4xx and 5xx refusals forward their status, body, and content type via `send_denial_response` when supported, or accept and close with code 1008. It forwards the selected subprotocol, relays raw ASGI text and binary frames, and cancels the sibling task when either peer disconnects.

{{< doc proxy_websocket >}}
