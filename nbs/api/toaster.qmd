---
title: Toaster
description: Session-backed toast notifications with HTMX injection for FastHTML apps
module: fasthtml.toaster
---

Queue toast notifications in the user session with `add_toast` and inject them into responses automatically via `setup_toasts`.

```python
app, rt = fast_app()
setup_toasts(app)

@rt
def save(sess):
    add_toast(sess, 'Saved', 'success')
    return P('Done')
```

{{< doc setup_toasts >}}

{{< doc add_toast >}}

{{< doc Toast >}}

## Helpers

{{< doc toast_after >}}

{{< doc render_toasts >}}
