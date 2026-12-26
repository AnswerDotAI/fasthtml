"""The `FastHTML` subclass of `Starlette`.

Create an app with `app = FastHTML()`. The `@rt` decorator adds routes (`rt = app.route`), inferring what it can from the function:

    @rt
    def index(): ...      # GET,POST /
    @rt
    def foo(): ...        # GET,POST /foo
    @rt('/hi')
    def get(): ...        # GET /hi (function named after a verb handles just that verb)
    @rt('/cards/{id}')
    class Cards: ...      # class route group: each verb-named method (get, patch, ...) becomes a handler

The decorated function doubles as a URL builder, so links never need hardcoded paths:

    A('More', href=foo.to(a=1))   # <a href="/foo?a=1"> `.to()` fills path params; the rest become query params.
    Div('...', hx_get=foo)        # route functions work directly as htmx attr values: hx-get="/foo"

Handlers return FT trees (from `fastcore.xml`), rendered as HTML automatically: a full page for regular requests, a bare fragment for HTMX requests. In a full page, top-level `Title`, `Meta`, `Link`, and `Style` items go in `<head>`; the rest goes in `<body>`. Strings are sent as HTML, dicts as JSON, and a Starlette `Response` is sent untouched. A return tuple may mix content with special items: any `HttpHeader` (e.g. from `cookie()` or `HtmxResponseHeaders()`) becomes a response header, any `BackgroundTask` runs after the response is sent, and the rest renders as content. `Redirect` picks the right redirect mechanism for HTMX vs regular requests, and `FtResponse` wraps FT content when you need the status code or headers.

Handler parameters are filled from the request: each is looked up in path, cookie, header (snake_case names match Hyphen-Case headers), query, then form data, and cast by calling its annotation on the value. Hyphens in form/query names match underscores in handler parameters and typed body fields. Exact names take precedence within each source. Dictionary and request access retain the original keys. `bool`, `int`, and `date` get smart string parsing; `UploadFile` passes through. Repeated params take the last value unless annotated `list[T]`, which collects them all. A param with no annotation and no special name is ignored, with a warning. A dataclass, TypedDict, namedtuple, or any annotated class collects the whole form body; a `__from_request__` classmethod customizes construction. A missing required param is a 400, a failed cast a 404. These special names need no annotation:

    req, ws   the Request / WebSocket connection
    sess      session dict
    app       the FastHTML app
    state     app.state
    scope     ASGI scope
    auth      scope['auth']
    htmx      HtmxHeaders (parsed HX-* request headers)
    body      raw body text
    data      parsed form data as a dict
    api       ApiReturn (API vs browser dual responses)
    send      websocket send function
    hdrs,ftrs the per-request copies of the app's `hdrs`/`ftrs` (head and footer content)
    htmlkw    the per-request copy of the app's `<html>` attrs
    bodykw    the per-request copy of the app's `<body>` attrs
    resp      the handler's response (injected into `after` functions)

`before`/`after` functions (app-level, with `Beforeware` skip patterns, or per-route `before=`) get the same param injection as handlers. A `before` returning a value responds with it and skips the handler (the usual auth-guard pattern).

See the [Handling Handlers tutorial](https://www.fastht.ml/docs/ref/handlers.md) for worked examples of the above.

Docs: https://www.fastht.ml/docs/api/core.md"""
__all__ = ['empty', 'htmx_hdrs', 'fh_cfg', 'htmx_resps', 'DEF_MAXPART', 'htmx_exts', 'htmxsrc', 'htmx4src', 'fhjsscr', 'surrsrc', 'scopesrc', 'viewport', 'charset', 'def_htmx_cfg', 'cors_allow', 'iframe_scr', 'all_meths', 'devtools_loc', 'parsed_date', 'snake2hyphens', 'HtmxHeaders', 'HttpHeader', 'HtmxResponseHeaders', 'form2dict', 'parse_form', 'ApiReturn', 'JSONResponse', 'flat_xt', 'Beforeware', 'EventStream', 'signal_shutdown', 'uri', 'decode_uri', 'qp', 'flat_tuple', 'noop_body', 'respond', 'needs_page_shell', 'split_head', 'can_inject_ft', 'Redirect', 'get_key', 'def_hdrs', 'Lifespan', 'BearerSessionMiddleware', 'FastHTML', 'HostRoute', 'nested_name', 'serve', 'until_disconnect', 'cancel_on_disconnect', 'Client', 'RouteFuncs', 'APIRouter', 'cookie', 'reg_re_param', 'StaticNoCache', 'StaticImmutable', 'vurl', 'add_sig_param', 'into', 'MiddlewareBase', 'FtResponse', 'unqid']
import json, uuid, inspect, types, asyncio, logging, random, contextlib, itsdangerous, hashlib, signal, subprocess
from uuid import uuid5, NAMESPACE_URL
from fastcore.utils import *
from fastcore.xml import *
from fastcore.meta import use_kwargs_dict, delegates, splice_sig
from fastcore.style import S
from types import UnionType, SimpleNamespace as ns
from typing import get_args, get_origin, Union, Mapping, List, Any, Callable
from datetime import datetime, date
from dataclasses import dataclass
from inspect import Parameter, get_annotations
from functools import partialmethod, update_wrapper
from http import cookies
from urllib.parse import urlencode, parse_qs, quote, unquote, urlsplit, urlunsplit
from copy import deepcopy
from warnings import warn
from dateutil import parser as dtparse
from uuid import uuid4, UUID
from base64 import b64encode, b64decode
from .starlette import *
from starlette.testclient import TestClient
from python_multipart.exceptions import MultipartParseError
from python_multipart.multipart import parse_options_header

def _params(f):
    ...
empty = Parameter.empty

def parsed_date(s: str):
    """Convert `s` to a datetime"""
    ...

def snake2hyphens(s: str):
    """Convert `s` from snake case to hyphenated and capitalised"""
    ...
htmx_hdrs = dict(boosted='HX-Boosted', current_url='HX-Current-URL', history_restore_request='HX-History-Restore-Request', prompt='HX-Prompt', request='HX-Request', request_type='HX-Request-Type', source='HX-Source', target='HX-Target', trigger_name='HX-Trigger-Name', trigger='HX-Trigger')

@dataclass
class HtmxHeaders:
    """Parsed HX-* request headers"""
    boosted: str | None = None
    current_url: str | None = None
    history_restore_request: str | None = None
    prompt: str | None = None
    request: str | None = None
    request_type: str | None = None
    source: str | None = None
    target: str | None = None
    trigger_name: str | None = None
    trigger: str | None = None

    def __bool__(self):
        ...

def _get_header(h, k):
    ...

def _get_htmx(h):
    ...

def _mk_list(t, v):
    ...
fh_cfg = AttrDict(indent=True)
_special_names = {'request', 'session', 'scope', 'data', 'htmx', 'app', 'state', 'auth', 'send', 'api', 'body', 'hdrs', 'ftrs', 'bodykw', 'htmlkw', 'resp', 'self'}

def _param_name(arg):
    ...

def _check_anno(arg, anno):
    """Check for common annotation issues; returns warning string or None"""
    ...

def _fix_anno(t, o):
    """Create appropriate callable type for casting a `str` to type `t` (or first type in `t` if union)"""
    ...

def _form_arg(k, v, d):
    """Get type by accessing key `k` from `d`, and use to cast `v`"""
    ...

@dataclass
class HttpHeader:
    """A response header as a k,v pair"""
    k: str
    v: str

def _to_htmx_header(s):
    ...
htmx_resps = dict(location=None, push_url=None, redirect=None, refresh=None, replace_url=None, reswap=None, retarget=None, reselect=None, trigger=None, trigger_after_settle=None, trigger_after_swap=None)

@use_kwargs_dict(**htmx_resps)
def HtmxResponseHeaders(**kwargs):
    """HTMX response headers"""
    ...

def _annotations(anno):
    """Same as `get_annotations`, but also works on namedtuples"""
    ...

def _is_body(anno):
    ...

def _formitem(form, k):
    """Return item `k`, accepting hyphens for underscores and unwrapping single-item form lists"""
    ...

def form2dict(form: FormData) -> dict:
    """Convert starlette form data to a dict"""
    ...
DEF_MAXPART = 100 * 1024 * 1024

async def parse_form(req: Request) -> FormData:
    """Starlette errors on empty multipart/json forms and 500s on malformed multipart, so this handles those situations"""
    ...

async def _from_body(conn, anno, data):
    """Create an instance of the annotated type from pre-parsed `data`"""
    ...

class ApiReturn:
    """Request param: call with browser and API responses; returns kwargs as JSON if the client accepts `application/json`, else `norm`"""

    @classmethod
    async def __from_request__(cls, data, req):
        ...

    def __init__(self, isapi=False):
        ...

    def __call__(self, norm=None, **kw):
        ...

    def __bool__(self):
        ...

class JSONResponse(JSONResponseOrig):
    """Same as starlette's version, but auto-stringifies non serializable types"""

    def render(self, content: Any) -> bytes:
        ...

class _Params:
    """Resolve a handler's arguments against an HTTP request or one WebSocket frame."""
    aliases = ((HtmxHeaders, 'htmx'), (Starlette, 'app'), (HTTPConnection, 'request'), (State, 'state'))

    def __init__(self, conn, form, hdrs=None):
        ...

    async def named(self, name):
        ...

    def values(self, arg):
        ...

    def field(self, p):
        ...

    async def resolve(self, p: Parameter):
        """Resolve a handler parameter from its annotation, a special name, or a request field."""
        ...

    async def bind(self, params):
        ...

    async def call(self, f, params):
        """Inject request arguments and run synchronous handlers in a worker thread."""
        ...

def _flat(items, types):
    ...

def flat_xt(lst):
    """Flatten lists"""
    ...

class Beforeware:
    """Wrap a `before` function with `skip` path patterns that bypass it"""

    def __init__(self, f, skip=None):
        ...

    def __repr__(self):
        ...

async def _handle(f, /, *args, **kwargs):
    ...

def _wrap_ws(handler):
    ...

async def _send_ws(ws, resp):
    ...

def _ws_endp(recv, conn=None, disconn=None):
    ...

def EventStream(s, headers=None):
    """Create a text/event-stream response from `s`"""
    ...

def signal_shutdown():
    """Return an `asyncio.Event` set when uvicorn receives a shutdown signal"""
    ...

def uri(_arg, **kwargs):
    """Create a URI by URL-encoding `_arg` and appending query parameters from `kwargs`"""
    ...

def decode_uri(s):
    """Decode a URI created by `uri()` back into argument and keyword dict"""
    ...

def qp(p: str, **kw) -> str:
    """Add parameters kw to path p"""
    ...
from starlette.convertors import StringConvertor
StringConvertor.regex = '[^/]*'

@patch
def to_string(self: StringConvertor, value: str) -> str:
    ...

@patch
def url_path_for(self: HTTPConnection, name: str, **path_params):
    ...
_verbs = dict(get='hx-get', post='hx-post', put='hx-put', delete='hx-delete', patch='hx-patch', link='href')

def _url_for(req, t):
    """Generate URL for route `t` using request `req`"""
    ...

def _find_targets(req, resp):
    """Find and convert route targets in response attributes to URLs"""
    ...

def _to_xml(req, resp, indent):
    """Convert response to XML string with target URL resolution"""
    ...
_iter_typs = (tuple, list, map, filter, range, types.GeneratorType)

def flat_tuple(o):
    """Flatten nested iterables into a single tuple"""
    ...

def noop_body(c, req):
    """Default Body wrap function which just returns the content"""
    ...

def respond(req, heads, bdy):
    """Default FT response creation function"""
    ...

def needs_page_shell(req, resp=()):
    """Should FastHTML wrap `resp` in an HTML document?"""
    ...

def _part_resp(req, resp):
    """Partition response into HTTP headers, background tasks, and content"""
    ...

def _canonical(req):
    ...

def split_head(content):
    """Separate head elements from the rest of a page's content."""
    ...

def _xt_cts(req, resp):
    """Extract content and headers, render as full page or fragment"""
    ...

def _is_ft_resp(resp):
    """Check if response is a FastTag-compatible type"""
    ...

def can_inject_ft(resp):
    """Can an `after` hook append FastTags to this handler result?"""
    ...

def _resp(req, resp, cls=empty, status_code=200):
    """Create appropriate HTTP response from request and response data"""
    ...

class Redirect:
    """Use HTMX or Starlette RedirectResponse as required to redirect to `loc`"""

    def __init__(self, loc):
        ...

    def __response__(self, req):
        ...
htmx_exts = {'morph': 'https://cdn.jsdelivr.net/npm/idiomorph@0.7.3/dist/idiomorph-ext.min.js', 'head-support': 'https://cdn.jsdelivr.net/npm/htmx-ext-head-support@2.0.4/head-support.js', 'preload': 'https://cdn.jsdelivr.net/npm/htmx-ext-preload@2.1.1/preload.js', 'class-tools': 'https://cdn.jsdelivr.net/npm/htmx-ext-class-tools@2.0.1/class-tools.js', 'loading-states': 'https://cdn.jsdelivr.net/npm/htmx-ext-loading-states@2.0.1/loading-states.js', 'multi-swap': 'https://cdn.jsdelivr.net/npm/htmx-ext-multi-swap@2.0.0/multi-swap.js', 'path-deps': 'https://cdn.jsdelivr.net/npm/htmx-ext-path-deps@2.0.0/path-deps.js', 'remove-me': 'https://cdn.jsdelivr.net/npm/htmx-ext-remove-me@2.0.0/remove-me.js', 'debug': 'https://unpkg.com/htmx.org@1.9.12/dist/ext/debug.js', 'ws': 'https://cdn.jsdelivr.net/npm/htmx-ext-ws@2.0.3/ws.js', 'ws4': 'https://cdn.jsdelivr.net/npm/htmx.org@4.0.2/dist/ext/hx-ws.min.js', 'chunked-transfer': 'https://cdn.jsdelivr.net/npm/htmx-ext-transfer-encoding-chunked@0.4.0/transfer-encoding-chunked.js', 'sse4': 'https://cdn.jsdelivr.net/npm/htmx.org@4.0.2/dist/ext/hx-sse.min.js', 'live': 'https://cdn.jsdelivr.net/npm/htmx.org@4.0.2/dist/ext/hx-live.min.js', 'multipart': 'https://cdn.jsdelivr.net/npm/htmx.org@4.0.2/dist/ext/hx-multipart.min.js'}
htmxsrc = Script(src='https://cdn.jsdelivr.net/npm/htmx.org@2.0.7/dist/htmx.js')
htmx4src = Script(src='https://cdn.jsdelivr.net/npm/htmx.org@4.0.2/dist/htmx.min.js')
fhjsscr = Script(src='https://cdn.jsdelivr.net/gh/answerdotai/fasthtml-js@1.0.13/fasthtml.js')
surrsrc = Script(src='https://cdn.jsdelivr.net/gh/answerdotai/surreal@main/surreal.js')
scopesrc = Script(src='https://cdn.jsdelivr.net/gh/gnat/css-scope-inline@main/script.js')
viewport = Meta(name='viewport', content='width=device-width, initial-scale=1, viewport-fit=cover')
charset = Meta(charset='utf-8')

def get_key(key=None, fname='.sesskey'):
    """Get session key from `key` param or read/create from file `fname`"""
    ...

def _list(o):
    """Wrap non-list item in a list, returning empty list if None"""
    ...

def _setup_req(req, body_wrap):
    ...

def _wrap_ex(f, status_code):
    """Wrap exception handler with FastHTML request processing"""
    ...
def_htmx_cfg = dict(metaCharacter='-', defaultTimeout=0, noSwap=[204, 304, '4xx', '5xx'])

def def_hdrs(htmx=True, htmx4=True, surreal=True, htmx_cfg=None):
    """Default headers for a FastHTML app"""
    ...
cors_allow = Middleware(CORSMiddleware, allow_credentials=True, allow_origins=['*'], allow_methods=['*'], allow_headers=['*'])
iframe_scr = Script(NotStr("\n    function sendmsg() {\n        window.parent.postMessage({height: document.documentElement.offsetHeight}, '*');\n    }\n\n    window.onload = function() {\n        sendmsg();\n\n        const ver = window.htmx?.version || '';\n        const isV4 = ver.startsWith('4.');\n        const mc = window.htmx?.config?.metaCharacter || ':';\n\n        if (isV4) {\n            document.body.addEventListener(`htmx${mc}after${mc}swap`, sendmsg);\n            document.body.addEventListener(`htmx${mc}after${mc}ws${mc}message`, sendmsg);\n        } else {\n            document.body.addEventListener('htmx:afterSettle', sendmsg);\n            document.body.addEventListener('htmx:wsAfterMessage', sendmsg);\n        }\n    };\n"))

class _LifespanCtx:

    def __init__(self, gen):
        ...

    async def __aenter__(self):
        ...

    async def __aexit__(self, *_):
        ...

    def __aiter__(self):
        ...

    async def __anext__(self):
        ...

def _log_bg_exc(t):
    ...

class Lifespan:
    """Combine `on_startup`/`on_shutdown` callbacks, background startup tasks, and an optional lifespan generator into one context manager"""

    def __init__(self, startup=None, shutdown=None, ls=None, bg=None):
        ...

    def __call__(self, app):
        ...

    async def _run(self, app):
        ...

class BearerSessionMiddleware(SessionMiddleware):
    """Accept signed session cookies through Authorization within `bearer_path`."""

    def __init__(self, app, secret_key, bearer_path='/', *, session_cookie: 'str'='session', max_age: 'int | None'=1209600, path: 'str'='/', same_site: "Literal['lax', 'strict', 'none']"='lax', https_only: 'bool'=False, domain: 'str | None'=None, partitioned: 'bool'=False):
        ...

    async def __call__(self, scope, receive, send):
        ...

class FastHTML(Starlette):
    """An HTML-first Starlette app: handler params filled from the request, FT returns rendered as pages or HTMX fragments"""

    def __init__(self, debug=False, routes=None, middleware=None, title: str='FastHTML page', exception_handlers=None, on_startup=None, on_shutdown=None, lifespan=None, hdrs=None, ftrs=None, exts=None, before=None, after=None, surreal=True, htmx=True, htmx4=True, htmx_cfg=None, default_hdrs=True, sess_cls=SessionMiddleware, secret_key=None, session_cookie='session_', max_age=365 * 24 * 3600, sess_path='/', same_site='lax', sess_https_only=False, sess_domain=None, key_fname='.sesskey', body_wrap=noop_body, htmlkw=None, nb_hdrs=False, canonical=True, max_part_size=DEF_MAXPART, **bodykw):
        ...

    def startup(self, f=None, bg=False):
        """Register a callback `f` to run on app startup, or as a managed background task if `bg=True`"""
        ...

    def shutdown(self, f):
        """Register a callback `f` to run on app shutdown"""
        ...

    def on_event(self, event_type):
        """Register a callback for `'startup'` or `'shutdown'` (Starlette-compatible API)"""
        ...

    def add_route(self, route):
        """Add or replace a route in the FastHTML app"""
        ...

    def _endp(self, f, body_wrap, before: Optional[Callable | tuple]=None):
        """Create endpoint wrapper with before/after middleware processing"""
        ...

    def _add_ws(self, func, path, conn, disconn, name, middleware):
        """Add websocket route to FastHTML app"""
        ...

    def ws(self, path: str=None, conn=None, disconn=None, name=None, middleware=None):
        """Add a websocket route at `path` (defaults to the function name)"""
        ...

    def add_websocket_route(self, path, func, conn=None, disconn=None, name=None, middleware=None):
        """Add a websocket route at `path` (Starlette-compatible API)"""
        ...

    def _add_route(self, func, path, methods, name, include_in_schema, body_wrap, host=None, before: Optional[Callable | tuple]=None):
        """Add HTTP route to FastHTML app with automatic method detection"""
        ...

    def route(self, path: str=None, methods=None, name=None, include_in_schema=True, body_wrap=None, host=None, before: Optional[Callable | tuple]=None):
        """Add a route at `path`"""
        ...

    def set_lifespan(self, value):
        """Set the lifespan context manager for the FastHTML app"""
        ...

    def static_route_exts(self, prefix='/', static_path='.', exts='static'):
        """Add a static route at URL path `prefix` with files from `static_path` and `exts` defined by `reg_re_param()`"""
        ...

    def static_route(self, ext='', prefix='/', static_path='.'):
        """Add a static route at URL path `prefix` with files from `static_path` and single `ext` (including the '.')"""
        ...

    def setup_ws(app, f=noop):
        ...

    def devtools_json(self, path=None, uuid=None):
        ...

    def session_cookies(self, values):
        """Sign the session values and return a cookie dict for HTTP requests."""
        ...

    def get_client(self, asink=False, **kw):
        """Get an httpx client with session cookies set from `**kw`"""
        ...

    def decode_session(self, cookie):
        """Decode a signed session cookie"""
        ...

    def get_testclient(self, **kw):
        """Get a `Client` with session cookies set from `**kw`"""
        ...

class HostRoute(Route):
    """Route with optional host-header constraint using Starlette's {param} pattern syntax"""

    def __init__(self, path, endpoint, *, host=None, **kwargs):
        ...

    def matches(self, scope):
        ...

    def __repr__(self) -> str:
        ...
all_meths = 'get post put delete patch head trace options'.split()

def _before_funcs(app_before, route_before, req):
    ...

def _mk_locfunc(f, p, name, app=None):
    """Create a location function wrapper with route path and to() method"""
    ...

def nested_name(f):
    """Get name of function `f` using '_' to join nested function names"""
    ...

def _route_pn(func, path, name):
    """Infer route name/function name/path from an endpoint or endpoint class"""
    ...
for o in all_meths:
    setattr(FastHTML, o, partialmethod(FastHTML.route, methods=o))

def serve(appname=None, app='app', host='0.0.0.0', port=None, reload=True, procs=None, **kwargs):
    """Run the app in an async server, with live reload set as the default."""
    ...

def _spawn(n):
    """Run this script `n` times over, numbering each copy in `FH_PROCNUM`, and wait for them all"""
    ...

async def _wait_disconnect(req):
    ...

async def until_disconnect(req, coro):
    """Await `coro`, cancelling it (and returning an empty response) if the client disconnects first"""
    ...

def cancel_on_disconnect(f=None, *, timeout=None):
    """Route decorator: cancel the handler when the client disconnects"""
    ...

class Client(TestClient):
    """A Starlette TestClient with a `session` property"""

    @property
    def session(self):
        ...

class RouteFuncs:
    """Attr-access store of named route functions (HTTP verb names excluded)"""

    def __init__(self):
        ...

    def __setattr__(self, name, value):
        ...

    def __getattr__(self, name):
        ...

    def __dir__(self):
        ...

class APIRouter:
    """Add routes to an app"""

    def __init__(self, prefix: str | None=None, body_wrap=noop_body):
        ...

    def _wrap_func(self, func, path, name):
        ...

    def __call__(self, path: str=None, methods=None, name=None, include_in_schema=True, body_wrap=None):
        """Add a route at `path`"""
        ...

    def __getattr__(self, name):
        ...

    def to_app(self, app):
        """Add routes to `app`"""
        ...

    def ws(self, path: str=None, conn=None, disconn=None, name=None, middleware=None):
        """Add a websocket route at `path` (defaults to the function name)"""
        ...
for o in all_meths:
    setattr(APIRouter, o, partialmethod(APIRouter.__call__, methods=o))

def cookie(key: str, value='', *args, max_age: 'int | None'=None, expires: 'datetime | str | int | None'=None, path: 'str | None'='/', domain: 'str | None'=None, secure: 'bool'=False, httponly: 'bool'=False, samesite: "Literal['lax', 'strict', 'none'] | None"='lax', partitioned: 'bool'=False):
    """Create a `Set-Cookie` response header using Starlette's cookie options."""
    ...

def reg_re_param(m, s):
    """Register a Starlette URL convertor named `m` matching regex `s`"""
    ...
reg_re_param('path', '.*?')
_static_exts = 'ico gif jpg jpeg webm css js woff png svg mp4 webp ttf otf eot woff2 txt html map pdf zip tgz gz csv mp3 wav ogg flac aac doc docx xls xlsx ppt pptx epub mobi bmp tiff avi mov wmv mkv xml yaml yml rar 7z tar bz2 htm xhtml apk dmg exe msi swf iso'.split()
reg_re_param('static', '|'.join(_static_exts))

class StaticNoCache(StaticFiles):
    """StaticFiles that sends `Cache-Control: no-cache`, so browsers revalidate on every use"""

    def file_response(self, *args, **kwargs):
        ...

class StaticImmutable(StaticFiles):
    """Like `StaticNoCache`, but marks responses as cacheable forever: for versioned URLs such as `vurl` links or content-hashed filenames"""

    def file_response(self, *args, **kwargs):
        ...

@flexicache(mtime_policy(arg=0))
def _vhash(p):
    ...

def vurl(path, root='.'):
    """Return `path` as a URL with a `v` query param hashing the file's contents, so the URL changes when the file does"""
    ...
from functools import wraps
from inspect import signature, isawaitable

def add_sig_param(f, name, typ=NoneType, kind=Parameter.KEYWORD_ONLY, default=Parameter.empty):
    """Add a parameter to a function's signature"""
    ...

class into:
    """Decorator to pass a route's return value into `func`, with keyword params added to the route signature"""

    def __init__(self, func):
        ...

    def __call__(self, f):
        ...

class MiddlewareBase:
    """Base for middleware: passes non-http/ws scopes through, else returns the `HTTPConnection`"""

    async def __call__(self, scope, receive, send) -> None:
        ...

class FtResponse:
    """Wrap an FT response with any Starlette `Response`"""

    def __init__(self, content, status_code: int=200, headers=None, cls=HTMLResponse, media_type: str | None=None, background: BackgroundTask | None=None):
        ...

    def __response__(self, req):
        ...

def unqid(seeded=False):
    """Random unique id, base64-encoded and prefixed with '_' so it's usable as an HTML id"""
    ...
devtools_loc = '/.well-known/appspecific/com.chrome.devtools.json'