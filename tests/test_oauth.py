import asyncio, json
from base64 import urlsafe_b64encode
from urllib.parse import urlparse, parse_qs

import pytest
from oauthlib.oauth2 import InvalidGrantError
from starlette.testclient import TestClient
from fasthtml import oauth
from fasthtml.common import FastHTML, Response
from fasthtml.oauth import EntraAppClient, AzureAppClient

TENANT,REDIR = 'my-tenant','http://localhost:8000/redirect'
PRE = f'https://login.microsoftonline.com/{TENANT}/oauth2/v2.0'
CLAIMS = dict(sub='sub-1', oid='oid-1', tid=TENANT, preferred_username='me@example.com', name='From Token')
USERINFO = dict(sub='sub-1', name='From Graph', email='me@example.com')

def _jwt(claims):
    enc = lambda d: urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=').decode()
    return f"{enc(dict(alg='none'))}.{enc(claims)}.sig"

def _token(**claims):
    return json.dumps(dict(access_token='at', token_type='Bearer', expires_in=3600, scope='email openid profile User.Read',
        id_token=_jwt({**CLAIMS, **claims})))

class _Resp:
    status_code = 200
    def __init__(self, text): self.text = text
    def raise_for_status(self): return self
    def json(self): return json.loads(self.text)

@pytest.fixture
def calls(monkeypatch):
    "Replace the token and userinfo endpoints, recording what they were sent"
    calls,body = {},{'token': _token()}
    class AsyncClient:
        async def __aenter__(self): return self
        async def __aexit__(self, *a): pass
        async def post(self, url, data=None, **kw):
            calls['post'] = (url, data)
            return _Resp(body['token'])
        async def get(self, url, headers=None, **kw):
            calls['get'] = (url, headers)
            return _Resp(json.dumps(USERINFO))
    monkeypatch.setattr(oauth.httpx2, 'AsyncClient', AsyncClient)
    calls['body'] = body
    return calls

def _cli(**kw): return EntraAppClient('cid', 'secret', TENANT, **kw)
def _info(cli): return asyncio.run(cli.retr_info('the-code', REDIR))

def test_alias(): assert AzureAppClient is EntraAppClient

def test_login_link():
    u = urlparse(_cli().login_link(REDIR, state='st', prompt='select_account'))
    q = parse_qs(u.query)
    assert f'{u.scheme}://{u.netloc}{u.path}' == f'{PRE}/authorize'
    assert q['client_id'] == ['cid'] and q['redirect_uri'] == [REDIR] and q['response_type'] == ['code']
    assert q['scope'] == ['openid profile email User.Read']
    assert q['state'] == ['st'] and q['prompt'] == ['select_account']

def test_token_exchange(calls):
    info = _info(_cli())
    url,data = calls['post']
    assert url == f'{PRE}/token'
    assert data == dict(code='the-code', redirect_uri=REDIR, client_id='cid', client_secret='secret', grant_type='authorization_code')
    assert calls['get'] == ('https://graph.microsoft.com/oidc/userinfo', {'Authorization': 'Bearer at'})
    # id_token claims are merged in, with Graph's userinfo winning on overlap
    assert info['oid'] == 'oid-1' and info['tid'] == TENANT
    assert info['name'] == 'From Graph' and info['email'] == 'me@example.com'

def test_oauth_redirect(calls):
    "The merged claims reach `get_auth` through the `OAuth` callback"
    class Auth(oauth.OAuth):
        def get_auth(self, info, ident, session, state): return Response(f'{ident} {info.oid} {info.tid} {info.name}')
    app = FastHTML(secret_key='test')
    Auth(app, _cli())
    assert TestClient(app).get('/redirect?code=the-code').text == f'sub-1 oid-1 {TENANT} From Graph'

def test_shared_client(calls):
    "Claims come from the token passed in, not from whoever logged in last"
    async def f():
        cli,toks = _cli(),[]
        for oid in 'ab':
            calls['body']['token'] = _token(oid=oid)
            toks.append(await cli.parse_response('the-code', REDIR))
        return [(await cli.get_info(t))['oid'] for t in toks]
    assert asyncio.run(f()) == ['a', 'b']

def test_scope_change(calls):
    "Entra grants `User.Read` for a requested Graph URI scope; oauthlib alone raises on that"
    scope = ['openid', 'profile', 'email', 'https://graph.microsoft.com/User.Read']
    with pytest.raises(Warning): oauth.GoogleAppClient('cid', 'secret', scope=scope).parse_request_body_response(_token())
    cli = _cli(scope=scope)
    _info(cli)
    assert cli.scope == scope
    assert parse_qs(urlparse(cli.login_link(REDIR)).query)['scope'] == [' '.join(scope)]

def test_token_error(calls):
    calls['body']['token'] = json.dumps(dict(error='invalid_grant'))
    with pytest.raises(InvalidGrantError): _info(_cli())

def test_no_id_token(calls):
    calls['body']['token'] = json.dumps(dict(access_token='at', token_type='Bearer'))
    assert _info(_cli()) == USERINFO

def test_id_key(calls):
    cli = _cli()
    assert asyncio.run(cli.retr_id('the-code', REDIR)) == 'sub-1'
    cli.id_key = 'oid'
    assert asyncio.run(cli.retr_id('the-code', REDIR)) == 'oid-1'

def test_logout_link():
    cli = _cli()
    assert cli.logout_link() == f'{PRE}/logout'
    assert cli.logout_link('https://myapp.com/login') == f'{PRE}/logout?post_logout_redirect_uri=https%3A%2F%2Fmyapp.com%2Flogin'
