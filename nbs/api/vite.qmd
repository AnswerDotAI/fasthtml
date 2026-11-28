---
title: Vite
description: Vite+ asset headers and development server integration for FastHTML
module: fasthtml.vite
---

Import `add_vite` and `vite_headers` explicitly from `fasthtml.vite` rather than `fasthtml.common`.

```python
from fasthtml.vite import add_vite, vite_headers
```

## Configuring an app

`add_vite` wires a Vite+ project under `<directory>/<dirname>` into a `FastHTML` app.

```python
app = FastHTML()
add_vite(app, directory='.')
```

In production mode (`dev=False`), `add_vite` mounts `<dirname>/dist` at `/<dirname>` with `StaticImmutable` and prepends the asset tags from `.vite/manifest.json` to `app.hdrs` on startup. Pass `build=True` to run `vp run build` before loading the manifest.

In development mode (`dev=True`), `add_vite` runs `vp dev` inside the app lifespan on `127.0.0.1:<port>`, waits up to 10 seconds for the server to listen, injects `/@vite/client` and `/src/<entry_file>` scripts for hot module replacement, and terminates the process on shutdown.

{{< doc add_vite >}}

## Reading manifest tags manually

Use `vite_headers` directly when you manage static serving yourself and only need the stylesheet, entry script, and modulepreload tags from `.vite/manifest.json`.

```python
hdrs = vite_headers('frontend/dist', entry='src/index.js', base='/frontend/')
```

{{< doc vite_headers >}}
