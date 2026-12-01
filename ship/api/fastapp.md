---
title: FastApp
description: The `fast_app` convenience wrapper for creating FastHTML apps and optional SQLite tables
module: fasthtml.fastapp
---

`fast_app` creates a configured `FastHTML` application (or `FastHTMLWithLiveReload` when `live=True`), its route decorator, and optional `fastlite` SQLite tables in one call.

```python
app, rt = fast_app()

@rt
def index(): return Titled('Home', P('Hello'))

serve()
```

{{< doc fast_app >}}
