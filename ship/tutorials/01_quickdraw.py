from fasthtml.common import *
from datetime import datetime

def render(r): return Li(A(r.name, href=room.to(id=r.id)))

app,rt,rooms,Room = fast_app('data/drawapp.db', render=render, id=int, name=str, created_at=str, pk='id')

@rt
def index():
    # The 'Input' id defaults to the same as the name, so you can omit it if you wish
    create_room = Form(Input(id="name", name="name", placeholder="New Room Name"),
        Button("Create Room"),
        hx_post=add_room, hx_target="#rooms-list", hx_swap="afterbegin")
    rooms_list = Ul(*rooms(order_by='id DESC'), id='rooms-list')
    return Titled("QuickDraw", create_room, rooms_list)

@rt
async def add_room(r:Room):
    r.created_at = datetime.now().isoformat()
    return rooms.insert(r)

@rt
async def room(id:int):
    r = rooms[id]
    return Titled(
        f"Room: {r.name}",
        H1(f"Welcome to {r.name}"),
        A(Button("Leave Room"), href="/"))

serve()
