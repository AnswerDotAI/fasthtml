'HTTP Basic Authentication middleware and logout helper for FastHTML apps.'

import base64, re
from fastcore.aio import maybe_await
from fasthtml.core import *
from fasthtml.starlette import *
from typing import Mapping
from hmac import compare_digest

auth_hdrs = {'WWW-Authenticate': 'Basic realm="login"'}

class BasicAuthMiddleware(MiddlewareBase):
    "HTTP and WebSocket Basic Auth middleware; stores authenticated user in `scope['auth']`, returning 401 (or WebSocket close 1000) on failure."
    def __init__(self,
        app, # Wrapped ASGI app
        cb, # Sync or async `cb(user, pwd)` verification predicate
        skip=None # Regex path patterns (anchored with `$`) exempt from auth
    ): self.app,self.cb,self.skip = app,cb,skip or []

    async def __call__(self, scope, receive, send) -> None:
        conn = await super().__call__(scope, receive, send)
        if not conn: return
        if not any(re.match(o+'$', conn.url.path) for o in self.skip):
            try: res = await self.authenticate(conn)
            except AuthenticationError: res = None
            if not res: res = Response('not authenticated', status_code=401, headers=auth_hdrs)
            if isinstance(res, Response):
                if scope["type"]=="websocket": return await send({"type":"websocket.close", "code":1000})
                return await res(scope, receive, send)
            scope["auth"] = res
        await self.app(scope, receive, send)

    async def authenticate(self, conn):
        if not (auth := conn.headers.get("Authorization")): return
        try:
            scheme, credentials = auth.split()
            if scheme.lower() != 'basic': return
            decoded = base64.b64decode(credentials).decode("ascii")
        except ValueError: raise AuthenticationError('Invalid credentials')
        user, _, pwd = decoded.partition(":")
        if await maybe_await(self.cb(user, pwd)): return user

def user_pwd_auth(
    lookup, # Username-to-password mapping or `lookup(user, pwd)` verifier (sync or async)
    skip=None, # Regex path patterns (anchored with `$`) exempt from auth
):
    "Return Basic Auth middleware. Reject empty credentials and the username `logout` before checking the password."
    if isinstance(lookup, Mapping): lookup = dict(lookup)
    def cb(user, pwd):
        if not user or user=='logout' or not pwd: return
        if callable(lookup): return lookup(user, pwd)
        return compare_digest(lookup.get(user, '').encode(), pwd.encode())
    return Middleware(BasicAuthMiddleware, cb=cb, skip=skip)

def basic_logout(request):
    "Return `{scheme}://logout:logout@{host}/` to overwrite browser-cached Basic Auth credentials with the rejected `'logout'` user."
    return f'{request.url.scheme}://logout:logout@{request.headers["host"]}/'
