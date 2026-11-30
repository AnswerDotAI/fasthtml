from fasthtml.common import *

app = FastHTML(exts='ws')
rt = app.route

msgs = []
@rt('/')
def home():
    return Div(hx_ws_connect='/ws')(
        Div(Ul(*[Li(m) for m in msgs], id='msg-list')),
        Form(Input(id='msg'), id='form', hx_ws_send=True)
    )

async def ws(msg:str):
    msgs.append(msg)
    await send(Partial(Ul(*[Li(m) for m in msgs], id='msg-list')))

send = app.setup_ws(ws)

serve()
