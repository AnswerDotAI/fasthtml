from fasthtml.common import *
from fasthtml.pico import *

id_curr = 'current-todo'
id_list = 'todo-list'
def tid(id): return f'todo-{id}'

@dataclass
class TodoItem():
    title: str; id: int = -1; done: bool = False
    def __ft__(self):
        show_lnk = AX(self.title, show.to(id=self.id), id_curr)
        edit_lnk = AX('edit',     edit.to(id=self.id), id_curr)
        dt = ' (done)' if self.done else ''
        return Li(show_lnk, dt, ' | ', edit_lnk, id=tid(self.id))

TODO_LIST = [TodoItem(id=0, title="Start writing todo list", done=True),
    TodoItem(id=1, title="???", done=False),
    TodoItem(id=2, title="Profit", done=False)]

app, rt = fast_app()

def mk_input(): return Input(id="new-title", name="title", placeholder="New Todo")

@rt
def index(req):
    add = Form(hx_post=add_item, target_id=id_list, hx_swap="beforeend")(
        Group(mk_input(), Button("Add"))
    )
    card = Card(Ul(*TODO_LIST, id=id_list),
        header=add, footer=Div(id=id_curr)),
    return Titled('Todo list', card)

@rt
def add_item(todo:TodoItem):
    todo.id = len(TODO_LIST)+1
    TODO_LIST.append(todo)
    return todo, Partial(mk_input())

def clr_details(): return Clear(f'#{id_curr}')
def find_todo(id): return next(o for o in TODO_LIST if o.id==id)

@rt
def edit(id:int):
    todo = find_todo(id)
    res = Form(hx_post=update, target_id=tid(id), id="edit")(
        Group(Input(id="title"), Button("Save")),
        Hidden(id="id"),
        CheckboxX(id="done", label='Done'),
    )
    return fill_form(res, todo)

@rt
def update(todo: TodoItem):
    fill_dataclass(todo, find_todo(todo.id))
    return todo, clr_details()

@rt
def rm(id:int):
    TODO_LIST.remove(find_todo(id))
    return Delete(f'#{tid(id)}'), clr_details()

@rt
def show(id:int):
    todo = find_todo(id)
    btn = Button('delete', hx_post=rm.to(id=todo.id))
    return Div(Div(todo.title), btn)

serve()

