'Session-backed toast notifications with HTMX injection for FastHTML apps.'

from fasthtml.core import can_inject_ft, needs_page_shell
from fasthtml.components import *
from fasthtml.xtend import *

tcid='fh-toast-container'
sk = "toasts"
_duration = 5000
toast_css = """
#fh-toast-container {
    position: fixed; inset: 20px 0; z-index: 1090; max-width: 80vw;
    display: flex; flex-direction: column; align-items: center;
    gap: 10px; pointer-events: none; margin: 0 auto;
}
.fh-toast {
    background-color: #333; color: white;
    padding: 12px 28px 12px 20px; border-radius: 4px;
    text-align: center; opacity: 0.9; position: relative;
    & > * { pointer-events: auto; };
    transition: opacity 150ms ease-in-out; min-width: 400px;
    @starting-style { opacity: 0.2; };
}
.fh-toast-dismiss {
    position: absolute; top: .2em; right: .4em;
    line-height: 1rem; padding: 0 .2em .2em .2em;
    border-radius: 15%; filter:drop-shadow(0 0 1px black);
    background: inherit; color:inherit;
    transition: filter 150ms ease-in-out;
    filter:brightness(0.8); &:hover { filter:brightness(0.9); }
}
.fh-toast-info { background-color: #2196F3; }
.fh-toast-success { background-color: #4CAF50; }
.fh-toast-warning { background-color: #FF9800; }
.fh-toast-error { background-color: #F44336; }
"""

js = '''htmx.onLoad(() => {
if (!htmx.find('#fh-toast-container')) {
    const ctn = document.createElement('div');
    ctn.id = 'fh-toast-container';
    document.body.appendChild(ctn);
    }
});'''

def Toast(
    message: str, # Toast text
    typ: str = "info", # Style: `'info'`, `'success'`, `'warning'`, or `'error'`
    dismiss: bool = False, # Include a dismiss `'x'` button?
    duration:int=_duration # Auto-remove delay in ms
):
    "Build a `.fh-toast.fh-toast-{typ}` `Div` that removes itself after `duration` ms."
    x_btn = Button('x', cls="fh-toast-dismiss", onclick="htmx.remove(this?.parentElement);") if dismiss else None
    return Div(
        Span(message),
        x_btn,
        cls=f"fh-toast fh-toast-{typ}",
        hx_on_transitionend=f"setTimeout(() => this?.remove(), {duration});")

def add_toast(
    sess, # Session mapping
    message: str, # Toast text
    typ: str = "info", # One of `'info'`, `'success'`, `'warning'`, `'error'`
    dismiss: bool = False # Include a dismiss `'x'` button?
):
    "Append `(message, typ, dismiss)` to `sess['toasts']`."
    assert typ in ("info", "success", "warning", "error"), '`typ` not in ("info", "success", "warning", "error")'
    if sess is None: return
    sess.setdefault(sk, []).append((message, typ, dismiss))

def render_toasts(sess, req=None):
    "Drain queued toasts into an out-of-band container, or use the HTMX 4 page or fragment format for `req`."
    duration = req.app.state.toast_duration if req else _duration
    content = [Toast(*args, duration=duration) for args in sess.pop(sk, [])]
    if not req or not req.app.htmx4: return Div(*content, id=tcid, hx_swap_oob=f'beforeend:#{tcid}')
    return Div(*content, id=tcid) if needs_page_shell(req) else Append(f'#{tcid}', *content)

def toast_after(resp, req, sess):
    "Inject queued toasts into markup or empty responses."
    if sess.get(sk) and can_inject_ft(resp): req.injects.append(render_toasts(sess, req))

def setup_toasts(
    app, # FastHTML app instance
    duration=_duration # Default auto-remove delay in ms
):
    "Store `duration` on `app.state.toast_duration`, append toast CSS/JS to `app.hdrs`, and register `toast_after` on `app.after`."
    app.state.toast_duration = duration
    app.hdrs += [Style(toast_css), Script(js)]
    app.after.append(toast_after)
