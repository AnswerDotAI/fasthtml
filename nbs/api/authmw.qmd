---
title: Basic Auth Middleware
description: HTTP Basic Authentication middleware and logout helper for FastHTML apps
module: fasthtml.authmw
---

Protect HTTP and WebSocket routes with HTTP Basic Authentication. Authenticated requests store the username in `scope['auth']`; unauthenticated HTTP requests receive status 401 with a `WWW-Authenticate` header, and unauthenticated WebSockets close with code 1000.

Import these helpers explicitly from `fasthtml.authmw` rather than `fasthtml.common`.

```python
from fasthtml.authmw import user_pwd_auth, basic_logout

auth = user_pwd_auth(admin='secret', skip=['/public.*'])
app, rt = fast_app(middleware=[auth])
```

{{< doc user_pwd_auth >}}

{{< doc BasicAuthMiddleware >}}

{{< doc basic_logout >}}
