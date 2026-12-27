'The `fast_app` convenience wrapper'

from fastcore.utils import *
from fastcore.meta import delegated, split_kwargs
from .basics import *

__all__ = ['fast_app']

def _get_tbl(tbl, /, render=None, **schema):
    schema.setdefault('transform', True)
    tbl.create(**schema)
    dc = tbl.dataclass()
    if render: dc.__ft__ = render
    return tbl,dc

@delegated(FastHTML, keep=True)
def fast_app(
    db_file:Optional[str]=None, # Database file name, if needed
    render:Optional[callable]=None, # Function used to render default database class
    *,
    tbls:Optional[dict]=None, # Experimental mapping from DB table names to dict table definitions
    live:bool=False, # Enable live reloading
    pico:Optional[bool]=None, # Include PicoCSS header?
    bodykw:Optional[dict]=None, # Attrs to add to the Body tag
    reload_attempts:Optional[int]=1, # Number of reload attempts when live reloading
    reload_interval:Optional[int]=1000, # Time between reload attempts in ms
    static_path:str=".",  # Where the static file route points to, defaults to root dir
    **kwargs
):
    """Create a FastHTML or FastHTMLWithLiveReload app, returning `(app, app.route)` when `db_file` is `None`.

    When `db_file` is given, opens it with `fastlite.database`, creates or migrates tables from `tbls` or kwargs (dict-valued kwargs create one table each; column-type kwargs create a single `items` table with `render` bound as `dc.__ft__`), and returns `(app, rt, tbl, dc)` for one table or `(app, rt, (tbl1, dc1), ...)` for multiple.

    `after`, `sess_cls` and `max_part_size` are now app options, like `title`. If a column shares an option name, pass the full schema in `tbls`, e.g. `tbls={'items': dict(id=int, after=str, pk='id')}`. Otherwise automatic migration can drop the column and its data."""
    from .pico import picolink
    opts,schema = split_kwargs(FastHTML, kwargs)
    if ifnone(pico, opts['default_hdrs']): opts['hdrs'] = (picolink, *(opts['hdrs'] or ()))

    App = FastHTML
    if live:
        from .live_reload import FastHTMLWithLiveReload
        App = partial(FastHTMLWithLiveReload, reload_attempts=reload_attempts, reload_interval=reload_interval)
    app = App(**opts, **(bodykw or {}))
    app.static_route_exts(static_path=static_path)
    if not db_file: return app,app.route

    from fastlite import database
    db = database(db_file)
    tbls = tbls or {}
    if schema:
        if isinstance(first(schema.values()), dict): tbls = schema
        else: tbls = {**tbls, 'items':dict(schema, render=render)}
    tables = [_get_tbl(db.t[name], **schema) for name,schema in tbls.items()]
    return app,app.route,*(tables[0] if len(tables)==1 else tables)
