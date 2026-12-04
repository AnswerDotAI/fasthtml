# Run with: python basic_app.py
from fasthtml.common import *
from fasthtml.pico import *

def render(todo):
    show_lnk = AX(todo.task, show.to(id=todo.id), 'current-todo')
    edit_lnk = AX('edit',     edit.to(id=todo.id), 'current-todo')
    dt = ' (done)' if todo.done else ''
    return Li(show_lnk, dt, ' | ', edit_lnk, id=f'todo-{todo.id}')

app,rt,todos,Todo = fast_app('data/todos.db', render, id=int, task=str, done=bool, pk='id')

@rt
def index():
    inp = Input(id="new-task", name="task", placeholder="New Todo")
    add = Form(Group(inp, Button("Add")),
        hx_post=create, target_id='todo-list', hx_swap="beforeend")
    card = Card(Ul(*todos(), id='todo-list'), header=add, footer=Div(id='current-todo')),
    return Titled('Todo list', card)

@rt
def create(todo:Todo): return todos.insert(todo), Partial(Input(id="new-task", name="task", placeholder="New Todo"))

@rt
def edit(id:int):
    res = Form(Group(Input(id="task"), Button("Save")),
        Hidden(id="id"), CheckboxX(id="done", label='Done'),
        hx_post=update, target_id=f'todo-{id}', id="edit")
    return fill_form(res, todos[id])

@rt
def update(todo: Todo): return todos.update(todo), clear('current-todo')

@rt
def show(id:int):
    todo = todos[id]
    btn = Button('delete', hx_post=rm.to(id=todo.id))
    return Div(Div(todo.task), btn)

@rt
def rm(id:int):
    todos.delete(id)
    return Delete(f'#todo-{id}'), clear('current-todo')

serve()

