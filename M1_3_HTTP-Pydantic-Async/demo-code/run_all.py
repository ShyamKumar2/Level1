"""Instructor check: runs every notebook top to bottom.

Needs once:  pip install httpx pydantic pydantic-settings ollama pandas nbclient ipykernel
             ollama pull gemma4:e2b        (chat model: writes answers)
             ollama pull embeddinggemma    (embedding model: turns text into vectors)
Run:   python run_all.py            check only, notebooks are not changed
       python run_all.py --save     also save the real model outputs into the notebooks
                                    (cells tagged "llm" are shipped empty: run this once on your Mac
                                    to fill them with what your own models say; starter notebooks stay empty)

If Ollama is not running, the cells tagged "llm" are skipped and everything else is still checked.
Cells tagged "raises-exception" show a planned error inside try/except, so they still run cleanly.
Cells tagged "web" call GitHub's public API; they need the internet and are skipped with the model cells when Ollama is off.
The practice API (practice_api.py) starts inside each notebook, so no server needs to be running.
"""
import shutil
import sys
from pathlib import Path

here = Path(__file__).parent
SAVE = "--save" in sys.argv
MODELS = ("gemma4:e2b", "embeddinggemma")
NOTEBOOKS = sorted((here / "snippets").glob("*.ipynb")) + [
    here / "demo1_order_reply.ipynb", here / "demo2_batch_triage.ipynb",
    here / "labs/lab1_starter.ipynb", here / "labs/lab1_solution.ipynb",
    here / "labs/lab2_starter.ipynb", here / "labs/lab2_solution.ipynb",
]


def ollama_ready():
    try:
        import ollama
    except ImportError:
        print("The ollama package is missing. In the terminal run:  pip install ollama")
        return False
    try:
        names = [m.model for m in ollama.list().models]
    except Exception:
        print("Ollama is not running. Open the Ollama app (or run  ollama serve  in a terminal).")
        return False
    ok = True
    for want in MODELS:
        if not any(n == want or n.startswith(want + ":") for n in names):
            print(f"{want} is not downloaded. In the terminal run:  ollama pull {want}")
            ok = False
    if ok:
        print("Ollama is running and both models are ready.\n")
    return ok


def main():
    try:
        import nbformat
        from nbclient import NotebookClient
    except ImportError:
        sys.exit("Please run:  pip install nbclient ipykernel nbformat")
    live = ollama_ready()
    if not live:
        print("-> Skipping the cells tagged 'llm' this time.\n")
        if SAVE:
            sys.exit("--save needs Ollama running, so the notebooks were not changed.")
    failed = 0
    for nb_path in NOTEBOOKS:
        nb = nbformat.read(nb_path, as_version=4)
        if not live:
            for c in nb.cells:
                if c.cell_type == "code" and {"llm", "web"} & set(c.metadata.get("tags", [])):
                    c.source = 'print("skipped: needs Ollama")'
        try:
            NotebookClient(nb, timeout=600, kernel_name="python3",
                           resources={"metadata": {"path": str(nb_path.parent)}}).execute()
            fails = [o.get("text", "") for c in nb.cells if c.cell_type == "code" for o in c.outputs
                     if o.get("output_type") == "stream" and "FAIL" in o.get("text", "")]
            if fails and "solution" in nb_path.name:
                raise RuntimeError("a model answer failed its check:\n" + "".join(fails))
            print("OK    " + str(nb_path.relative_to(here)) + ("   (starter: FAIL lines are expected)" if fails else ""))
            if SAVE:
                for cell in nb.cells:
                    cell.metadata.pop("execution", None)
                    if "starter" in nb_path.name and cell.cell_type == "code":
                        cell.outputs, cell.execution_count = [], None
                nbformat.write(nb, nb_path)
        except Exception as err:
            failed += 1
            print("FAIL  " + str(nb_path.relative_to(here)) + "\n" + str(err)[-1500:])
    for d in here.rglob("outputs"):          # files the notebooks wrote
        shutil.rmtree(d, ignore_errors=True)
    print(f"\n{len(NOTEBOOKS) - failed}/{len(NOTEBOOKS)} ran cleanly" + ("" if live else "  (model cells skipped)"))


if __name__ == "__main__":
    main()
