"""Interactive Python teaching diagrams for Jupyter and VS Code notebooks."""
from html import escape

__all__ = ["show_generator", "show_iterator", "show_map"]

def _preview(value):
    return escape(repr(value))

def _show(factory, title, source, explain, *, inputs=()):
    import ipywidgets as w
    from IPython.display import display

    panel = w.HTML()
    next_btn = w.Button(description="Next", icon="step-forward", button_style="primary")
    reset_btn = w.Button(description="Reset", icon="refresh")
    stream = None
    history = []
    state = "Ready"
    message = ""
    current = None

    def box(label, content, active=False):
        bg = "#e0f2fe" if active else "#f1f5f9"
        return (f'<div style="flex:1;min-width:110px;padding:14px;border:1px solid #94a3b8;'
                f'border-radius:9px;background:{bg};color:#172554">'
                f'<small>{escape(label)}</small><div style="font-size:18px;overflow-wrap:anywhere;'
                f'font-family:monospace;margin-top:8px">{content}</div></div>')

    def render():
        items = "".join(box(str(i), _preview(v), i == len(history)-1 and state == "Paused")
                        for i, v in enumerate(inputs))
        output = " ".join(f'<span style="display:inline-block;background:#dcfce7;color:#14532d;'
                          f'padding:6px 10px;margin:3px;border-radius:6px">{_preview(v)}</span>'
                          for v in history) or "No values yet"
        panel.value = f"""
        <div style="font-family:system-ui;color:#172554;background:#fff;border:1px solid #94a3b8;
        border-radius:14px;padding:20px;max-width:900px">
        <h2 style="margin:0 0 12px">{escape(title)}</h2>
        <pre style="background:#172554;color:#f8fafc;padding:16px;border-radius:8px;white-space:pre-wrap">{escape(source)}</pre>
        {('<p><b>Input values</b></p><div style="display:flex;gap:8px;flex-wrap:wrap">'+items+'</div>') if inputs else ''}
        <p><b>Execution state</b></p>
        <div style="display:flex;gap:10px;flex-wrap:wrap">
        {box("State", escape(state), True)}
        {box("Values produced", str(len(history)))}
        {box("Latest value", _preview(current) if history else "—", state == "Paused")}
        </div>
        <p style="padding:12px;background:#eff6ff;border-radius:8px">{escape(message)}</p>
        <p><b>Output history</b></p><div style="font-family:monospace">{output}</div>
        </div>"""

    def reset(_=None):
        nonlocal stream, state, message, current
        history.clear()
        current = None
        try:
            stream = iter(factory())
            state, message = "Ready", "Click Next to request the first value."
            next_btn.disabled = False
        except Exception as exc:
            state, message = "Error", f"{type(exc).__name__}: {exc}"
            next_btn.disabled = True
        render()

    def advance(_):
        nonlocal state, message, current
        try:
            current = next(stream)
            history.append(current)
            state = "Paused"
            message = explain(len(history)-1, current)
        except StopIteration:
            state, message = "Exhausted", "StopIteration: no more values. Reset to begin again."
            next_btn.disabled = True
        except Exception as exc:
            state, message = "Error", f"{type(exc).__name__}: {exc}"
            next_btn.disabled = True
        render()

    next_btn.on_click(advance)
    reset_btn.on_click(reset)
    reset()
    view = w.VBox([panel, w.HBox([next_btn, reset_btn])])
    display(view)
    return None


def show_generator(factory=None, *, source=None):
    """Visualize a generator. Pass a zero-argument factory for custom examples."""
    if factory is None:
        def factory():
            for i in range(1, 4):
                yield i
        source = source or "def generator_function():\n    for i in range(1, 4):\n        yield i\n\ngen = generator_function()\nnext(gen)"
    return _show(factory, "Generator execution", source or "gen = factory()\nnext(gen)",
                 lambda i, v: f"yield returned {v!r}. The generator is suspended until the next call.")


def show_iterator(values=(10, 20, 30)):
    """Visualize next() over a finite collection."""
    values = tuple(values)
    return _show(lambda: iter(values), "Iterator execution",
                 f"numbers = {list(values)!r}\nit = iter(numbers)\nnext(it)",
                 lambda i, v: f"next(it) returned item at index {i}: {v!r}. The cursor has advanced.",
                 inputs=values)


def show_map(values=(1, 2, 3, 4), func=None, *, expression=None):
    """Visualize lazy map() over a finite collection; provide your own callable."""
    values = tuple(values)
    if func is None:
        func = lambda x: x ** 2
        expression = expression or "lambda x: x ** 2"
    return _show(lambda: map(func, values), "Lazy map execution",
                 f"numbers = {list(values)!r}\nsquares = map({expression or 'func'}, numbers)\nnext(squares)",
                 lambda i, v: f"Input {values[i]!r} → function → {v!r}. Only this item was evaluated.",
                 inputs=values)

__all__ += ["show_pydantic", "show_async"]

def _teaching_panel(title, boxes):
    parts = "".join(
        f'<div style="flex:1;min-width:150px;border:1px solid #94a3b8;'
        f'background:{"#dbeafe" if active else "#f1f5f9"};padding:12px;border-radius:8px">'
        f'<b>{escape(label)}</b><pre style="white-space:pre-wrap;overflow-wrap:anywhere">{escape(str(value))}</pre></div>'
        for label, value, active in boxes
    )
    return f'<div style="background:white;color:#172554;padding:16px;border:1px solid #94a3b8;border-radius:12px"><h2>{escape(title)}</h2><div style="display:flex;gap:8px;flex-wrap:wrap">{parts}</div></div>'

def show_pydantic():
    """Validate editable input using Pydantic v2, one step at a time."""
    import ipywidgets as w
    from IPython.display import display
    from pydantic import BaseModel, ValidationError

    class Student(BaseModel):
        name: str
        age: int

    name = w.Text(value="Shyam", description="Name")
    age = w.Text(value="25", description="Age")
    strict = w.Checkbox(value=False, description="Strict mode")
    panel = w.HTML()
    next_btn = w.Button(description="Next", button_style="primary")
    reset_btn = w.Button(description="Reset")
    stage = 0
    data = {}
    result = "Not validated"
    def render():
        panel.value = _teaching_panel("Pydantic validation", [
            ("Input", repr(data if stage else {"name":name.value,"age":age.value}), stage == 1),
            ("Schema", "class Student(BaseModel):\n    name: str\n    age: int", stage == 2),
            ("Output", result, stage == 3)])
    def advance(_):
        nonlocal stage, data, result
        stage += 1
        if stage == 1:
            data = {"name":name.value, "age":age.value}
            name.disabled = age.disabled = strict.disabled = True
        elif stage == 3:
            try:
                model = Student.model_validate(data, strict=strict.value)
                result = repr(model.model_dump()) + "\nAge type: " + type(model.age).__name__
            except ValidationError as exc:
                result = str(exc)
            next_btn.disabled = True
        render()
    def reset(_=None):
        nonlocal stage, data, result
        stage, data, result = 0, {}, "Not validated"
        name.disabled = age.disabled = strict.disabled = next_btn.disabled = False
        render()
    next_btn.on_click(advance)
    reset_btn.on_click(reset)
    for control in (name, age, strict):
        control.observe(lambda change: render(), names="value")
    reset()
    display(w.VBox([name, age, strict, panel, w.HBox([next_btn, reset_btn])]))

def show_async():
    """Run real asyncio tasks and compare sequential and concurrent waiting."""
    import asyncio
    import time
    import ipywidgets as w
    from IPython.display import display

    mode = w.ToggleButtons(options=["Sequential", "Concurrent"])
    panel = w.HTML()
    next_btn = w.Button(description="Next / Run", button_style="primary")
    reset_btn = w.Button(description="Reset")
    states = {}
    events = []
    elapsed = 0.0
    running = False
    def render():
        panel.value = _teaching_panel("Async execution", [
            (f"Task {key}", value, value == "Awaiting") for key,value in states.items()
        ] + [("Event log", "\n".join(events) or "Click Next / Run", False),
             ("Elapsed", f"{elapsed:.2f} seconds", False)])
    def reset(_=None):
        nonlocal elapsed
        states.clear()
        states.update({key:"Pending" for key in "ABC"})
        events.clear()
        elapsed = 0.0
        next_btn.disabled = False
        render()
    async def run():
        nonlocal elapsed, running
        start = time.perf_counter()
        async def task(key):
            nonlocal elapsed
            states[key] = "Awaiting"
            events.append(f"{key} started")
            render()
            await asyncio.sleep(2)
            states[key] = "Completed"
            events.append(f"{key} completed")
            elapsed = time.perf_counter() - start
            render()
        try:
            if mode.value == "Concurrent":
                await asyncio.gather(*(task(key) for key in "ABC"))
            else:
                for key in "ABC":
                    await task(key)
        finally:
            running = False
            mode.disabled = reset_btn.disabled = False
            render()
    def advance(_):
        nonlocal running
        if running:
            return
        running = True
        next_btn.disabled = reset_btn.disabled = mode.disabled = True
        asyncio.get_running_loop().create_task(run())
    next_btn.on_click(advance)
    reset_btn.on_click(reset)
    mode.observe(lambda change: reset(), names="value")
    reset()
    display(w.VBox([mode, panel, w.HBox([next_btn, reset_btn])]))

# NumPy classroom extension. Each step records a fresh snapshot, not a live reference.
__all__.append("show_numpy")

def numpy_steps(topic: str) -> list:
    import numpy as np
    x = np.arange(10, 61, 10).reshape(2, 3)
    frames = []
    def add(caption, source, operation, result):
        def fmt(z):
            return str(z) if isinstance(z, (tuple, str)) else np.array2string(np.asarray(z), precision=3)
        frames.append([caption,fmt(source), operation, fmt(result)])
    if topic == "shape":
        for label, f in [("Count axes", "ndim"), ("Read the lengths", "shape"), ("Multiply the lengths", "size")]:
            add(label,x,"x."+f,getattr(x,f))
    elif topic == "column":
        for label, expr, y in [("One item","x[1, 2]",x[1,2]),("One row","x[0, :]",x[0,:]),("Drop the selected axis","x[:, 1]",x[:,1]),("Keep both axes","x[:, 1:2]",x[:,1:2])]:
            add(label,x,expr,str(y)+"\nshape "+str(y.shape))
    elif topic == "view":
        a = x[0]
        b = a[1:]
        c = b.copy()
        add("Original buffer",a,"part = x[1:]",b)
        add("Independent storage",b,"safe = part.copy()",c)
        b[0]=99
        add("Shared edit",b,"part[0] = 99","x = "+str(a))
        c[1]=0
        add("Private edit",b,"safe[1] = 0","safe = "+str(c)+"\nx = "+str(a))
    elif topic == "flat":
        for name,a in [("x",x),("x.T",x.T)]:
            for method in ["flatten","ravel"]:
                b=getattr(a,method)()
                add("Check shared memory",a,name+"."+method+"()",str(b)+"\nShared: "+str(np.shares_memory(a,b)))
    elif topic == "bias":
        b=np.array([1,2,3])
        for i,row in enumerate(x):
            add("Apply the same bias to run "+str(i+1),row,"+ "+str(b),row+b)
        add("Combine both rows",x,"x + bias",x+b)
        add("Compare a column bias",x,"x + [[1], [2]]",x+[[1],[2]])
    elif topic == "axes":
        for k in (0,1):
            for i,group in enumerate((x.T if k==0 else x)):
                add(("Service " if k==0 else "Run ")+str(i+1),group,"sum / "+str(group.size),group.mean())
            add("Remove axis "+str(k),x,"mean(axis="+str(k)+")",x.mean(axis=k))
    elif topic == "dot":
        u,v=np.array([3,4]),np.array([1,2])
        add("Pair coordinates",u,"* "+str(v),u*v)
        add("Sum the products",u*v,"sum()",(u*v).sum())
        add("Verify with dot",u,"dot with "+str(v),np.dot(u,v))
    elif topic == "matrix":
        a,b=np.arange(1,5).reshape(2,2),np.arange(5,9).reshape(2,2)
        add("Matching entries",a,"* "+str(b),a*b)
        for i,j in np.ndindex(2,2):
            add(f"Output [{i}, {j}]",a[i],"@ "+str(b[:,j]),a[i]@b[:,j])
        add("All four scores",a,"@ "+str(b),a@b)
    elif topic == "cosine":
        q=np.array([3.,4.])
        for label,v in [("Same direction",2*q),("Perpendicular",np.array([-4.,3.])),("Opposite",-q)]:
            add(label,q,"compare "+str(v),round(float((q/np.linalg.norm(q))@(v/np.linalg.norm(v))),3))
    else:
        raise ValueError("Choose shape, column, view, flat, bias, axes, dot, matrix or cosine")
    return frames

def show_numpy(topic: str = "shape") -> None:
    import ipywidgets as w
    from IPython.display import display
    steps = numpy_steps(topic)
    panel = w.HTML()
    prev, nxt, reset = [w.Button(description=t,layout=w.Layout(width="95px")) for t in ("Previous","Next","Reset")]
    nxt.button_style="primary"
    pos = 0
    def move(i):
        nonlocal pos
        pos = max(0,min(i,len(steps)-1))
        prev.disabled=pos==0
        nxt.disabled=pos==len(steps)-1
        title,*vals=steps[pos]
        body=""
        for j,(name,val) in enumerate(zip(("Input","Operation","Output"),vals)):
            changed=pos==0 or steps[pos-1][j+1]!=val
            bg="#b7f5df" if changed else "#edf2f8"
            body+=f'<div style="background:{bg};flex:1;min-width:150px;padding:12px;border-radius:10px">{name}<div style="white-space:pre-wrap;font:16px monospace;margin-top:10px">{escape(val)}</div></div>'
        panel.value=f'<div style="background:white;padding:14px;color:#112844"><b>{pos+1} / {len(steps)} · {escape(title)}</b><div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:10px">{body}</div></div>'
    prev.on_click(lambda _:move(pos-1))
    nxt.on_click(lambda _:move(pos+1))
    reset.on_click(lambda _:move(0))
    move(0)
    display(w.VBox([panel,w.HBox([prev,nxt,reset])]))
