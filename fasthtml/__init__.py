"""The fastest way to create an HTML app

Modules:

- `fasthtml.core`: The `FastHTML` subclass of `Starlette`.
- `fasthtml.proxy`: Streaming HTTP responses, bidirectional WebSocket forwarding, and prefix proxy routes
- `fasthtml.skill`: Write and review idiomatic FastHTML apps (Starlette, Uvicorn, HTMX, and fastcore's `FT` FastTags for server-rendered hypermedia).
- `fasthtml.vite`: Vite+ asset headers and development server integration for FastHTML"""

__version__ = "0.15.4"










from .core import *
