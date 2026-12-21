"""Interactive Python teaching diagrams for Jupyter and VS Code notebooks."""
from collections.abc import Callable, Iterable, Iterator
from html import escape
from typing import Any

__all__ = ["show_generator", "show_iterator", "show_map"]

def _preview(value: object) -> str:
    return escape(repr(value))

def _show(
    factory: Callable[[], Iterable[object]],
    title: str,
    source: str,
    explain: Callable[[int, object], str],
    *,
    inputs: tuple[object, ...] = (),
) -> None:
    import ipywidgets as w  # type: ignore[import-untyped]
    from IPython.display import display as display_widget

    display: Callable[[object], None] = display_widget

    panel = w.HTML()
    next_btn = w.Button(description="Next", icon="step-forward", button_style="primary")
    reset_btn = w.Button(description="Reset", icon="refresh")
    stream: Iterator[object] | None = None
    history: list[object] = []
    state = "Ready"
    message = ""
    current = None

    def box(label: str, content: str, active: bool = False) -> str:
        bg = "#e0f2fe" if active else "#f1f5f9"
        return (f'<div style="flex:1;min-width:110px;padding:14px;border:1px solid #94a3b8;'
                f'border-radius:9px;background:{bg};color:#172554">'
                f'<small>{escape(label)}</small><div style="font-size:18px;overflow-wrap:anywhere;'
                f'font-family:monospace;margin-top:8px">{content}</div></div>')

    def render() -> None:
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

    def reset(_: object = None) -> None:
        nonlocal stream, state, message, current
        history.clear()
        current = None
        stream = None
        try:
            stream = iter(factory())
            state, message = "Ready", "Click Next to request the first value."
            next_btn.disabled = False
        except Exception as exc:
            state, message = "Error", f"{type(exc).__name__}: {exc}"
            next_btn.disabled = True
        render()

    def advance(_: object) -> None:
        nonlocal state, message, current
        if stream is None or next_btn.disabled:
            return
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


def show_generator(
    factory: Callable[[], Iterable[object]] | None = None, *, source: str | None = None
) -> None:
    """Visualize a generator. Pass a zero-argument factory for custom examples."""
    if factory is None:
        def default_generator() -> Iterator[int]:
            for i in range(1, 4):
                yield i
        factory = default_generator
        source = source or "def generator_function():\n    for i in range(1, 4):\n        yield i\n\ngen = generator_function()\nnext(gen)"
    _show(
        factory, "Generator execution", source or "gen = factory()\nnext(gen)",
        lambda i, v: f"yield returned {v!r}. The generator is suspended until the next call.",
    )


def show_iterator(values: Iterable[object] = (10, 20, 30)) -> None:
    """Visualize next() over a finite collection."""
    values = tuple(values)
    _show(
        lambda: iter(values), "Iterator execution",
        f"numbers = {list(values)!r}\nit = iter(numbers)\nnext(it)",
        lambda i, v: f"next(it) returned item at index {i}: {v!r}. The cursor has advanced.",
        inputs=values,
    )


def show_map(
    values: Iterable[Any] = (1, 2, 3, 4, 5),
    func: Callable[[Any], object] | None = None,
    *,
    expression: str | None = None,
) -> None:
    """Show actual lazy map execution, one next() call per click."""
    import ipywidgets as w
    from IPython.display import display as display_widget

    display: Callable[[object], None] = display_widget

    values = tuple(values)
    square = func is None
    transform: Callable[[Any], object] = (lambda x: x ** 2) if func is None else func
    expression = expression or ("lambda x: x ** 2" if square else "func")
    name = "squares" if square else "results"
    stream = map(transform, values)
    history: list[object] = []
    state = "Ready"
    message = "Click Next. No values have been calculated yet."
    panel = w.HTML()
    next_btn = w.Button(description="Next", icon="play", button_style="primary")
    reset_btn = w.Button(description="Reset", icon="refresh")

    def box(
        label: str, content: str, bg: str = "#f8fafc",
        color: str = "#172554", border: str = "#cbd5e1",
    ) -> str:
        return f'''<div style="flex:1;min-width:65px;text-align:center;padding:12px;
            background:{bg};color:{color};border:1px solid {border};border-radius:9px">
            <small>{escape(label)}</small><div style="font: bold 20px monospace;
            margin-top:6px;overflow-wrap:anywhere">{content}</div></div>'''

    def render() -> None:
        n = len(history)
        active = n-1 if state == "Paused" else -1
        inputs = "".join(box(f"Index {i}", _preview(v),
            "#dbeafe" if i == active else "#f8fafc",
            "#1d4ed8" if i == active else "#172554",
            "#3b82f6" if i == active else "#cbd5e1") for i, v in enumerate(values))
        outputs = "".join(box(f"Index {i}", _preview(history[i]) if i < n else "—",
            "#dcfce7" if i < n else "#f8fafc",
            "#166534" if i < n else "#64748b") for i in range(len(values)))
        if state == "Paused":
            calculation = (f"{values[active]!r} ** 2 = {history[-1]!r}" if square
                           else f"f({values[active]!r}) = {history[-1]!r}")
        else:
            calculation = {"Ready":"Waiting for next()", "Exhausted":"StopIteration",
                           "Error":"Execution error"}[state]
        code = escape(f"numbers = {list(values)!r}\n{name} = map({expression}, numbers)")
        row = "display:flex;gap:8px;flex-wrap:wrap"
        arrow = '<div style="text-align:center;color:#64748b;font-size:25px">↓</div>'
        badge = {"Ready":"#e2e8f0","Paused":"#dcfce7","Exhausted":"#fee2e2","Error":"#fee2e2"}[state]
        panel.value = f'''<div style="font-family:system-ui;background:white;color:#172554;
            padding:20px;border:1px solid #cbd5e1;border-radius:14px;max-width:900px">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
            <h2 style="margin:0">Lazy map() execution</h2>
            <span style="background:{badge};padding:5px 12px;border-radius:20px">{state}</span></div>
            <pre style="background:#172554;color:#dbeafe;padding:16px;border-radius:8px;white-space:pre-wrap">{code}
<span style="color:#86efac">next({name})</span></pre>
            <p><b>Input values</b></p><div style="{row}">{inputs or "Empty input"}</div>
            {arrow}
            <div style="text-align:center;background:#f8fafc;border:1px solid #cbd5e1;border-radius:9px;padding:16px">
            <small>{'Lambda function' if expression.startswith('lambda') else 'Mapping function'}</small>
            <p><code>{escape(expression)}</code></p>
            <div style="font:bold 21px monospace;overflow-wrap:anywhere">{escape(calculation)}</div></div>
            {arrow}
            <p><b>Output history</b></p><div style="{row}">{outputs or "No output slots"}</div>
            <div style="{row};margin-top:16px">{box("Values generated", f"{n} / {len(values)}")}
            {box("Remaining values", str(len(values)-n))}</div>
            <p style="background:#eff6ff;padding:12px;border-radius:8px">{escape(message)}</p>
            </div>'''

    def advance(_: object) -> None:
        nonlocal state, message
        if next_btn.disabled:
            return
        try:
            result = next(stream)
            history.append(result)
            state = "Paused"
            message = "Only this item was evaluated during this call to next()."
        except StopIteration:
            state = "Exhausted"
            message = "The iterator is exhausted. Python raises StopIteration."
            next_btn.disabled = True
        except Exception as exc:
            state = "Error"
            message = f"{type(exc).__name__}: {exc}"
            next_btn.disabled = True
        render()

    def reset(_: object) -> None:
        nonlocal stream, state, message
        stream = map(transform, values)
        history.clear()
        state = "Ready"
        message = "Click Next. No values have been calculated yet."
        next_btn.disabled = False
        render()

    next_btn.on_click(advance)
    reset_btn.on_click(reset)
    render()
    display(w.VBox([panel, w.HBox([next_btn, reset_btn])]))
