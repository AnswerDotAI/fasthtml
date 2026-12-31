---
title: Basic Auth Middleware
description: HTTP Basic Authentication middleware and logout helper for FastHTML apps
module: fasthtml.authmw
---

Protect HTTP and WebSocket routes with HTTP Basic Authentication. Authenticated requests store the username in `scope['auth']`; unauthenticated HTTP requests receive status 401 with a `WWW-Authenticate` header, and unauthenticated WebSockets close with code 1000.

Pass `user_pwd_auth` a mapping of usernames to passwords. It copies the mapping and compares passwords with `hmac.compare_digest`. Here the username is `admin`. Paths matching a `skip` pattern need no credentials.

```python
from fasthtml.common import fast_app
from fasthtml.authmw import user_pwd_auth, basic_logout

auth = user_pwd_auth({'admin': 'secret'}, skip=['/public.*'])
app, rt = fast_app(middleware=[auth])
```

To check credentials against a database, pass `user_pwd_auth(verify)` instead. Define `verify(user, pwd)` as a sync or async function that returns true for a valid login. Empty credentials and the username `logout` never reach the verifier.

{{< doc user_pwd_auth >}}

{{< doc BasicAuthMiddleware >}}

{{< doc basic_logout >}}
