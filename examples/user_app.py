# Run with: python user_app.py
# At signin, enter a user/pw combination and if it doesn't exist, it will be created.
from fasthtml.common import *
from fastlite import *
from fasthtml.pico import *

db = database('data/utodos.db')
class User: name:str; pwd:str
class Todo: id:int; title:str; done:bool; name:str; details:str
users = db.create(User, pk='name')
todos = db.create(Todo)

id_curr = 'current-todo'
def tid(id): return f'todo-{id}'

def lookup_user(u,p):
    try: user = users[u]
    except NotFoundError: user = users.insert(name=u, pwd=p)
    return user.pwd==p

authmw = user_pwd_auth(lookup_user, skip=[r'/favicon\.ico', r'/static/.*', r'.*\.css'])

def before(auth): todos.xtra(name=auth)

app = FastHTML(middleware=[authmw], before=before,
    hdrs=(picolink,
        Style(':root { --pico-font-size: 100%; }')))
rt = app.route

app.static_route_exts()

@patch
def __ft__(self:Todo):
    show_lnk = AX(self.title, show.to(id=self.id), id_curr)
    edit_lnk = AX('edit',     edit.to(id=self.id), id_curr)
    dt = '✅ ' if self.done else ''
    return Li(dt, show_lnk, ' | ', edit_lnk, Hidden(id="id", value=self.id), id=tid(self.id))

def mk_input(): return Input(id="new-title", name="title", placeholder="New Todo")
def clr_details(): return Clear(f'#{id_curr}')

@rt
def index(request, auth):
    add = Form(Group(mk_input(), Button("Add")),
        hx_post=create, target_id='todo-list', hx_swap="beforeend")
    card = Card(Ul(*todos(), id='todo-list'),
        header=add, footer=Div(id=id_curr)),
    top = Grid(Div(A('logout', href=basic_logout(request)), style='text-align: right'))
    return Titled(f"{auth}'s todo list", top, card)

@rt
def rm(id:int):
    todos.delete(id)
    return Delete(f'#{tid(id)}'), clr_details()

@rt
def create(todo:Todo): return todos.insert(todo), Partial(mk_input())

@rt
def edit(id:int):
    res = Form(Group(Input(id="title"), Button("Save")),
        Hidden(id="id"), CheckboxX(id="done", label='Done'),
        hx_post=update, target_id=tid(id), id="edit")
    return fill_form(res, todos[id])

@rt
def update(todo: Todo): return todos.upsert(todo), clr_details()

@rt
def show(id:int):
    todo = todos[id]
    btn = Button('delete', hx_post=rm.to(id=todo.id))
    return Div(Div(todo.title), btn)

serve()

