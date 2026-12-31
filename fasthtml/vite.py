"""Vite+ asset headers and development server integration for FastHTML

Import explicitly from `fasthtml.vite` rather than `fasthtml.common`. Production apps mount a built `dist/` directory and inject hashed asset tags from `.vite/manifest.json`. Pass `build=True` to run `vp run build` on startup before loading the manifest. Development mode (`dev=True`) runs `vp dev` inside the application lifespan for hot module replacement.

```python
from fasthtml.common import FastHTML
from fasthtml.vite import add_vite, vite_headers

app = FastHTML()
add_vite(app, directory='.')
```
"""

__all__ = ['vite_headers', 'add_vite']

import json, subprocess
from pathlib import Path
from fastcore.aio import aproc
from fastcore.net import wait_port_async
from .components import Link, Script
from .core import FastHTML, StaticImmutable

def vite_headers(
    outdir, # Build directory containing `.vite/manifest.json`
    entry='src/index.js', # Entry key in the Vite manifest
    base='/', # Public URL prefix, matching Vite's build `base`
):
    "Read a Vite manifest and return its stylesheets, entry script, and module preloads."
    manifest = json.loads((Path(outdir)/'.vite/manifest.json').read_text())
    seen = {entry}
    def _imported(name):
        for imp in manifest[name].get('imports', []):
            if imp in seen: continue
            seen.add(imp)
            yield from _imported(imp)
            yield manifest[imp]

    def _url(path): return f"{base.rstrip('/')}/{path.lstrip('/')}"
    entry_chunk = manifest[entry]
    imported = list(_imported(entry))
    css = dict.fromkeys(p for chunk in [entry_chunk, *imported] for p in chunk.get('css', ()))
    return [
        *(Link(rel='stylesheet', href=_url(p)) for p in css),
        Script(type='module', src=_url(entry_chunk['file'])),
        *(Link(rel='modulepreload', href=_url(chunk['file'])) for chunk in imported),
    ]

def _add_vite_dev(app, pwd, base, entry, port):
    host = '127.0.0.1'
    url = f'http://{host}:{port}{base}'
    previous = app.router.lifespan_context
    async def lifespan(app):
        async with aproc('vp', 'dev', '--host', host, '--port', str(port), '--strictPort',
                         '--base', f'{base}/', '--logLevel', 'warn', cwd=pwd) as proc:
            await wait_port_async(port, host=host, proc=proc, max_wait=10)
            app.hdrs[0:0] = [Script(type='module', src=f'{url}/{path}') for path in ('@vite/client', entry)]
            async with previous(app) as state: yield state
    app.set_lifespan(lifespan)

def add_vite(
    app:FastHTML, # FastHTML application to configure
    entry_file='index.js', # Entry filename under `<dirname>/src/`
    dirname='frontend', # Subdirectory holding the Vite project, also used as URL prefix
    directory='.', # Base directory containing `dirname`
    dev=False, # Own a localhost `vp dev` server with hot module replacement
    port=5173, # Port for the `vp dev` server when `dev=True`
    build=False, # Run `vp run build` on startup before loading the manifest
):
    "Configure a FastHTML app to serve Vite+ assets or own a localhost `vp dev` server."
    pwd = Path(directory).resolve()/dirname
    base,entry = f'/{dirname}',f'src/{entry_file}'
    if dev: return _add_vite_dev(app, pwd, base, entry, port)
    outdir = pwd/'dist'
    app.mount(base, app=StaticImmutable(directory=outdir, check_dir=False), name=dirname)
    @app.startup
    def _():
        if build: subprocess.run(['vp', 'run', 'build'], cwd=pwd, check=True)
        app.hdrs[0:0] = vite_headers(outdir, entry=entry, base=base)
