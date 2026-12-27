from fasthtml.common import *
from starlette.testclient import TestClient, WebSocketDenialResponse
import httpx2, socket, sys, tempfile, uvicorn
from fastcore.net import start_server
from fasthtml.proxy import ProxyResponse, proxy_headers, proxy_routes, proxy_websocket
from contextlib import contextmanager
from threading import Thread
from starlette.applications import Starlette
from starlette.routing import Route, WebSocketRoute
from starlette.responses import StreamingResponse


def test_reuse_table_schema():
    tables = dict(notes=dict(id=int, text=str, pk='id', render=lambda n: P(n.text)))
    for _ in range(2):
        _,_,notes,Note = fast_app(':memory:', tbls=tables, max_part_size=1024)
        assert Note(text='hello').__ft__()[0] == 'hello'

def test_live_reload_disconnect():
    live,_ = fast_app(live=True)
    with TestClient(live).websocket_connect('/live-reload'): pass

app, rt = fast_app()
setup_toasts(app)

@rt("/set-toast-get")
def get(session):
    add_toast(session, "Toast get", "info")
    return RedirectResponse('/see-toast')

@rt("/set-toast-post")
def post(session: dict):
    add_toast(session, "Toast post", "info")
    return RedirectResponse('/see-toast')

@rt("/see-toast")
def get(session): return Titled("Hello, world!")

@rt("/empty-json")
def get(): return {}

@rt("/see-toast-ft-response")
def get(session):
    add_toast(session, "Toast FtResponse", "info")
    return FtResponse(Titled("Hello, world!"), status_code=201)

def test_toasts():
    with TestClient(app) as cli:
        cli.get('/set-toast-get', follow_redirects=False)
        assert cli.get('/empty-json').json() == {}
        assert 'Toast get' in cli.get('/see-toast').text
        assert 'Toast get' not in cli.get('/see-toast').text
        cli.post('/set-toast-post', follow_redirects=False)
        assert 'Toast post' in cli.get('/see-toast').text
        res = cli.get('/see-toast-ft-response')
        assert res.status_code == 201 and 'Hello, world!' in res.text and 'Toast FtResponse' in res.text
        assert 'id="fh-toast-container"' in res.text

@contextmanager
def running_server(app, uds=None):
    with (start_server(str(uds)) if uds else socket.create_server(('127.0.0.1', 0))) as sock:
        server = uvicorn.Server(uvicorn.Config(app, port=0, log_level='error'))
        thread = Thread(target=server.run, kwargs=dict(sockets=[sock]), daemon=True)
        thread.start()
        url = f'UNIX://{uds}/' if uds else f'http://127.0.0.1:{sock.getsockname()[1]}'
        try:
            with httpx2.Client(transport=httpx2.HTTPTransport(uds=str(uds)) if uds else None, timeout=5) as c: c.get('http://localhost/' if uds else url).raise_for_status()
            yield url
        finally:
            server.should_exit = True
            thread.join(5)
            assert not thread.is_alive()

def test_discord_login():
    from fasthtml.oauth import OAuth, DiscordAppClient
    provider,app = FastHTML(sess_cls=None),FastHTML(secret_key='test')
    @provider.post('/token')
    def token(req, code:str):
        assert req.headers['authorization']=='Basic YTpi'
        return dict(access_token=code+'-token', token_type='Bearer')
    @provider.get('/')
    def profile(req): return dict(id='alice' if req.headers.get('authorization')=='Bearer abc-token' else None)
    class Login(OAuth):
        def get_auth(self, info, ident, session, state): return Response(ident)
    client = DiscordAppClient('a', 'b')
    Login(app, client)
    assert 'integration_type=0' in client.login_link('https://example.org/redirect')
    with running_server(provider) as url, TestClient(app) as browser:
        client.token_url,client.info_url = url+'/token',url+'/'
        assert browser.get('/redirect?code=abc').text=='alice'

async def echo_http(request):
    body = await request.body()
    response = StreamingResponse(iter([body[:1], body[1:]]), status_code=201, headers={
        'content-type': request.headers.get('content-type', 'application/octet-stream'),
        'x-path': request.scope['raw_path'].decode(), 'x-query': request.url.query, 'x-method': request.method,
        'x-transfer-encoding': request.headers.get('transfer-encoding', ''),
        'x-private': request.headers.get('x-private', ''), 'x-auth': request.headers.get('authorization', ''),
        'x-user': request.headers.get('x-user', ''), 'x-secret': request.headers.get('x-secret', ''),
        'x-cookie': request.headers.get('cookie', '')})
    if request.query_params.get('setcookie'): response.headers['set-cookie'] = 'sid=alice'
    response.raw_headers += [(b'x-tag', value.encode()) for value in request.headers.getlist('x-tag')]
    return response

async def echo_ws(ws):
    if status := ws.query_params.get('deny'): return await ws.send_denial_response(Response(f'denied {status}', status_code=int(status), media_type='text/plain'))
    await ws.accept(subprotocol='echo')
    await ws.send_text(ws.headers.get('x-api-token', ''))
    await ws.send_text(await ws.receive_text())
    await ws.send_bytes(await ws.receive_bytes())
    await ws.close(code=1000)

def test_proxy():
    upstream = Starlette(routes=[
        Route('/', echo_http, methods=['GET', 'PATCH']),
        Route('/{path:path}', echo_http, methods=['GET', 'PATCH']),
        WebSocketRoute('/', echo_ws),
        WebSocketRoute('/ws', echo_ws),
    ])
    with running_server(upstream) as url:
        async def forward_http(request):
            return ProxyResponse(request, url, headers=proxy_headers(request.headers, exclude=(b'authorization',)))
        async def forward_ws(ws):
            await proxy_websocket(ws, url.replace('http', 'ws')+'/ws?'+ws.url.query, headers=[(b'x-api-token', b'user:key')])
        async def check(conn):
            if conn.headers.get('x-deny'): return Response('blocked', status_code=403, media_type='text/plain')
        def app_headers(conn):
            return proxy_headers(conn.headers, exclude=('authorization', 'cookie'),
                set={'x-user': 'alice', 'x-secret': None, 'x-api-token': 'user:key'})
        app = Starlette(routes=[
            Route('/', forward_http, methods=['GET', 'PATCH']),
            WebSocketRoute('/ws', forward_ws),
            *proxy_routes('/app', lambda conn: url, headers=app_headers, before=check, ws=True),
        ])
        with TestClient(app) as proxy:
            body = b'["a", {"b":2}]'
            headers = [('Content-Type', 'application/json'), ('X-Tag', 'a'), ('X-Tag', 'b'),
                ('Connection', 'keep-alive'), ('Connection', 'x-private'), ('X-Private', 'internal'), ('Authorization', 'private')]
            res = proxy.patch('/?q=one&q=two', content=body, headers=headers)
            assert (res.status_code, res.content) == (201, body)
            assert res.headers['content-type']=='application/json' and res.headers['x-query']=='q=one&q=two'
            assert (res.headers['x-method'], res.headers['x-private'], res.headers['x-auth']) == ('PATCH', '', '')
            assert res.headers.get_list('x-tag') == ['a', 'b']
            res = proxy.get('/')
            assert res.content == b'' and res.headers['x-transfer-encoding'] == ''
            assert proxy.request('GET', '/', content=iter([body[:1], body[1:]])).content == body
            # Pooled client never leaks upstream Set-Cookie across callers
            assert proxy.get('/?setcookie=1').headers['set-cookie'] == 'sid=alice'
            proxy.cookies.clear()
            assert proxy.get('/').headers['x-cookie'] == ''
            # Prefix proxy: before guard, 307 redirect, path quoting, and header stripping/setting
            assert proxy.get('/app', headers={'x-deny': '1'}, follow_redirects=False).status_code == 403
            redir = proxy.get('/app?a=1&b=2', follow_redirects=False)
            assert (redir.status_code, redir.headers['location']) == (307, '/app/?a=1&b=2')
            res = proxy.get('/app/sub/a b?k=v', headers={'Authorization': 'no', 'X-User': 'bob', 'X-Secret': 'leaked'})
            assert (res.status_code, res.headers['x-path'], res.headers['x-query']) == (201, '/sub/a%20b', 'k=v')
            assert (res.headers['x-user'], res.headers['x-secret'], res.headers['x-auth']) == ('alice', '', '')
            with proxy.websocket_connect('/app/ws', subprotocols=['echo']) as ws:
                assert ws.receive_text() == 'user:key'
                ws.send_text('hi')
                assert ws.receive_text() == 'hi'
                ws.send_bytes(b'ok')
                assert ws.receive_bytes() == b'ok'
                assert ws.receive()['code'] == 1000
            try:
                with proxy.websocket_connect('/app/ws', headers={'x-deny': '1'}): assert False
            except WebSocketDenialResponse as e: assert (e.status_code, e.text) == (403, 'blocked')
            with proxy.websocket_connect('/ws', subprotocols=['echo']) as ws:
                assert ws.accepted_subprotocol == 'echo'
                assert ws.receive_text() == 'user:key'
                ws.send_text('hello')
                assert ws.receive_text() == 'hello'
                ws.send({'type':'websocket.receive', 'text':None, 'bytes':b'\x00bytes'})
                assert ws.receive_bytes() == b'\x00bytes'
                assert ws.receive()['code'] == 1000
            for status in (400, 401, 403, 404, 429, 502):
                try:
                    with proxy.websocket_connect(f'/ws?deny={status}'): assert False
                except WebSocketDenialResponse as e:
                    assert (e.status_code, e.text) == (status, f'denied {status}')
                    assert e.headers['content-type'].startswith('text/plain')
    if sys.platform != 'win32':
        with tempfile.TemporaryDirectory(dir='/tmp') as td, running_server(upstream, Path(td)/'u.sock') as uurl:
            routes = [*proxy_routes('/u', uurl, ws=True), WebSocketRoute('/direct', lambda ws: proxy_websocket(ws, uurl))]
            with TestClient(Starlette(routes=routes)) as up:
                assert up.get('/u/hi').headers['x-path'] == '/hi'
                with up.websocket_connect('/u/ws', subprotocols=['echo']) as ws: assert ws.receive_text() == ''
                with up.websocket_connect('/direct', subprotocols=['echo']) as ws: assert ws.receive_text() == ''
