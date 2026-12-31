from fasthtml.common import *
import asyncio
from asyncio import Event
from multipart_response.fasthtml import MultipartResponse, Part


app, rt = fast_app(exts="multipart")

stop_event = Event()
count = 0
divisors = (1, 2, 4)

@rt
def index():
    return Div(
        Div(
            hx_multipart_connect="/tick", 
            hx_multipart_close="stop",
        ),
        Button("Stop", hx_get="/stop", hx_swap="none"),
        *[P(f"d{d}: ", id=f"d{d}") for d in divisors],
    )

@rt
def stop(): stop_event.set()

async def parts(start=0):
    global count
    count = max(count,start)
    while not stop_event.is_set():
        count += 1
        for d in divisors:
            if count % d == 0: yield Part(P(f"d{d}: {count//d}"), hx_target=f"#d{d}", hx_part_id=str(count))
        await asyncio.sleep(1)
    stop_event.clear()
    yield Part(hx_trigger="stop")


@rt
def tick(hx_last_part_id:str=None): return MultipartResponse(parts(int(hx_last_part_id) if hx_last_part_id else 0))

serve()
