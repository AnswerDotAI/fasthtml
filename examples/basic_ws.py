from asyncio import sleep
from fasthtml.common import *

app = FastHTML(exts='ws')
rt = app.route

def mk_inp(**kw): return Input(id='msg', **kw)
nid = 'notifications'

@rt('/')
async def get():
    cts = Div(
        Div(id=nid),
        Form(mk_inp(), id='form', hx_ws_send=True),
        hx_ws_connect='/ws')
    return Titled('Websocket Test', cts)

async def on_connect(send): await send(Div('Hello, you have connected', id=nid, hx_swap_oob='true'))
async def on_disconnect( ): print('Disconnected!')

@app.ws('/ws', conn=on_connect, disconn=on_disconnect)
async def ws(msg:str, send):
    await send(Div('Hello ' + msg, id=nid, hx_swap_oob='true'))
    await sleep(2)
    return Div('Goodbye ' + msg, id=nid, hx_swap_oob='true'), mk_inp(hx_swap_oob='true')

serve()

