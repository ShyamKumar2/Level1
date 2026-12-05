"""Instructor check: runs every notebook top to bottom.

Needs:  the Ollama app running, and once:  ollama pull gemma4:e2b
        pip install ollama nbclient ipykernel   (VS Code's Jupyter extension usually installs the last two)
        pip install mypy                        (optional: two cells use it; without it they print a hint)
Run:    python run_all.py            check only, notebooks are not changed
        python run_all.py --save     also save the real gemma4:e2b outputs into the notebooks (starter notebooks stay empty)
                                     Cells that talk to the model are shipped with empty outputs: run this once on your Mac
                                     to fill them with what your own model says.

Cells tagged "raises-exception" are the planned mistakes: they are allowed to fail.
If nbclient is not installed, the plain .py backups in py-backup/ are run instead.
"""
import shutil
import subprocess
import sys
from pathlib import Path

here = Path(__file__).parent
SAVE = "--save" in sys.argv
NOTEBOOKS = sorted((here / "snippets").glob("*.ipynb")) + [
    here / "demo1_chat_models.ipynb",
    here / "demo2_streaming.ipynb",
    here / "labs/lab1_starter.ipynb",
    here / "labs/lab1_solution.ipynb",
    here / "labs/lab2_starter.ipynb",
    here / "labs/lab2_solution.ipynb",
]


MODEL = "gemma4:e2b"


def ollama_ready():
    """Stop early with a clear message if Ollama or the model is missing."""
    try:
        import ollama
    except ImportError:
        print("The ollama package is missing. In the terminal run:  pip install ollama")
        return False
    try:
        names = [m.model for m in ollama.list().models]
    except Exception:
        print("Ollama is not running. Open the Ollama app (or run  ollama serve  in a terminal) and try again.")
        return False
    if MODEL not in names:
        print(f"{MODEL} is not downloaded. In the terminal run:  ollama pull {MODEL}")
        return False
    print(f"Ollama is running and {MODEL} is ready.\n")
    return True


def tidy():
    for name in ("typing_check.py", "protocol_check.py"):      # files the mypy cells write
        for junk in here.rglob(name):
            junk.unlink()
    for cache in list(here.rglob(".mypy_cache")) + list(here.rglob("__pycache__")):
        shutil.rmtree(cache, ignore_errors=True)


def run_notebooks():
    import nbformat
    from nbclient import NotebookClient

    failed = 0
    for nb_path in NOTEBOOKS:
        nb = nbformat.read(nb_path, as_version=4)
        try:
            NotebookClient(nb, timeout=600, kernel_name="python3", resources={"metadata": {"path": str(nb_path.parent)}}).execute()
            fails = [o.get("text", "") for c in nb.cells if c.cell_type == "code" for o in c.outputs
                     if o.get("output_type") == "stream" and "FAIL" in o.get("text", "")]
            if fails and "solution" in nb_path.name:
                raise RuntimeError("a model answer failed its check:\n" + "".join(fails))
            print("OK    " + str(nb_path.relative_to(here)) + ("   (starter: FAIL lines are expected)" if fails else ""))
            if SAVE:
                for cell in nb.cells:
                    cell.metadata.pop("execution", None)
                    if "starter" in nb_path.name and cell.cell_type == "code":   # pupils start from empty outputs
                        cell.outputs, cell.execution_count = [], None
                nbformat.write(nb, nb_path)
        except Exception as err:  # a cell failed that was not a planned mistake
            failed += 1
            print("FAIL  " + str(nb_path.relative_to(here)) + "\n" + str(err)[-1500:])
    return len(NOTEBOOKS), failed


def run_py_backups():
    files = sorted((here / "py-backup/snippets").glob("*.py")) + [
        here / "py-backup/demo1_chat_models.py", here / "py-backup/demo2_streaming.py",
        here / "py-backup/labs/lab1_solution.py", here / "py-backup/labs/lab2_solution.py"]
    failed = 0
    for f in files:
        r = subprocess.run([sys.executable, f.name], capture_output=True, text=True, cwd=f.parent)
        bad = r.returncode != 0 or "FAIL" in r.stdout
        failed += bad
        print(("FAIL  " if bad else "OK    ") + str(f.relative_to(here)))
        if bad:
            print(r.stdout[-500:], r.stderr[-800:])
    return len(files), failed


if not ollama_ready():
    sys.exit(1)
try:
    import nbclient  # noqa: F401
    total, failed = run_notebooks()
except ImportError:
    print("nbclient not installed: running the .py backups instead (pip install nbclient ipykernel to check the notebooks)\n")
    total, failed = run_py_backups()
tidy()
print(f"\n{total - failed}/{total} ran cleanly")
