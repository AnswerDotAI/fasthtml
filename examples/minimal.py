from random import random
from fasthtml.common import *

app,rt = fast_app( hdrs=[Script(src='example.js')])

@rt('/rnd', host='b.localhost')
def rnd2(): return P("I am not random!")

@rt
def rnd(): return P(random())

@rt
def index(): return Titled( 'Hello', Div(P('click'), hx_post=rnd))

print(app.routes)
#serve(log_level=logging.WARNING)
serve()

