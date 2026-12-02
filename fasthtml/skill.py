r"""Write and review idiomatic FastHTML apps (HTMX 4, `<hx-partial>`-first server-rendered hypermedia on Starlette, Uvicorn, and fastcore `FT` FastTags).

### Idioms

- HTMX 4 default: `metaCharacter='-'`, `defaultTimeout=0`, `noSwap=[204, 304, '4xx', '5xx']` (`htmx_cfg=` overrides, `htmx4=False` for HTMX 2); opt-in inheritance via `_inherited` (`hx_target_inherited`, `hx_swap_inherited`).
- `<hx-partial>`-first (over `hx_swap_oob`): triggers usually omit `hx_target`/`hx_swap` (`hx_post=save`), routes return partials (`Partial(el)`→`#el.id` `outerHTML`; `Partial(sel, *c, swap=...)` `innerHTML` default; `Replace`, `Morph` `outerMorph`/`innerMorph`, `Append`, `Prepend`, `Before`, `After`, `Clear`, `Delete`; `Partials(*els)` for multi-target). Partials-only responses skip primary swap    /`''` beside a partial leaves caller intact; use `Clear`/`Delete`
- responses: HTMX requests return partials or fragments (caller `target_id`/`hx_swap` for relative targets or page nav); normal requests add document boilerplate.
- FT: Python call; positional children, keyword attributes; return FT or tuple. No templates, serializers, or JSON-rendering pipeline.
- not FastAPI-compatible, not for JSON APIs; JS-native web components and vanilla JS, not React/Vue/Svelte.
- Pico CSS, `fastlite`, Surreal, `css-scope-inline`: bundled, optional; SQLAlchemy/`fastsql` and any CSS framework work.
- `@rt`: function-name path; GET+POST default. Normally no verb restrictions. When needed, `@rt('/x')` + `def get(...)` infers GET; no redundant `methods=`.
- handler references: `hx_post=save`, `href=edit.to(id=record.id)`; no copied URL strings.
- typed handler arguments bind form/query fields; `req`, `sess`, `auth` injected. No FastAPI `Depends`, `Form`, `response_model`.
- components: small functions; record rendering: `__ft__`. No controller/form-class framework.
- `Titled`: meta title + H1 + `Container`.
- shared auth: Beforeware; authorize actions as well as pages.
- `from fasthtml.common import *`; `app,rt = fast_app()`; `serve()`; no `__main__` guard.
"""
