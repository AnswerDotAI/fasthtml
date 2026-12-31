from fasthtml.common import *
from fastlite import *
from fasthtml.pico import *

db = database('data/todos.db')
todos = db.t.todos
if todos not in db.t: todos.create(id=int, task=str, done=bool, pk='id')
Todo = todos.dataclass()

id_curr = 'current-todo'
def tid(id): return f'todo-{id}'

css = Style(':root { --pico-font-size: 100%; }')
auth = user_pwd_auth({'user': 's3kret'}, skip=[r'/favicon\.ico', r'/static/.*', r'.*\.css'])
app = FastHTML(hdrs=(picolink, css), middleware=[auth])
rt = app.route

app.static_route_exts()

@patch
def __ft__(self:Todo):
    show_lnk = AX(self.task, show.to(id=self.id), id_curr)
    edit_lnk = AX('edit',     edit.to(id=self.id), id_curr)
    dt = ' (done)' if self.done else ''
    return Li(show_lnk, dt, ' | ', edit_lnk, id=tid(self.id))

def mk_input(): return Input(id="new-task", name="task", placeholder="New Todo")
def clr_details(): return Clear(f'#{id_curr}')

@rt
def index(request):
    add = Form(Group(mk_input(), Button("Add")),
        hx_post=create, target_id='todo-list', hx_swap="beforeend")
    card = Card(Ul(*todos(), id='todo-list'),
        header=add, footer=Div(id=id_curr)),
    return Titled('Todo list', card)

@rt
def rm(id:int):
    todos.delete(id)
    return Delete(f'#{tid(id)}'), clr_details()

@rt
def create(todo:Todo): return todos.insert(todo), Partial(mk_input())

@rt
def edit(id:int):
    res = Form(Group(Input(id="task"), Button("Save")),
        Hidden(id="id"), CheckboxX(id="done", label='Done'),
        hx_post=update, target_id=tid(id), id="edit")
    return fill_form(res, todos[id])

@rt
def update(todo: Todo): return todos.update(todo), clr_details()

@rt
def show(id:int):
    todo = todos[id]
    btn = Button('delete', hx_post=rm.to(id=todo.id))
    return Div(Div(todo.task), btn)

serve()

