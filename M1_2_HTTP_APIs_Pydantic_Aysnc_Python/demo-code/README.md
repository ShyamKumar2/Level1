# HTTP APIs, Pydantic and Async Python: demo code

All code is in Jupyter notebooks. Each code cell starts with `# Cell n`, the number the script uses in its `[RUN: notebook, cell n]` cues; `cells n–m` means run those cells one after another. Snippet and demo notebooks have topic headings only. The lab notebooks still name their slide.

## Set up once

```
pip install httpx pydantic pydantic-settings ollama pandas nbclient ipykernel
ollama pull gemma4:e2b        # chat model (writes answers)
ollama pull embeddinggemma    # embedding model (turns text into vectors)
```

Python 3.11 or newer. Open the Ollama app before running cells tagged `llm`. Cells tagged `llm` (need Ollama) and `web` (need the internet) are shipped with empty outputs. Run `python run_all.py --save` once on your Mac to fill them in.

## The practice API

`practice_api.py` is a small web server for an online store, written with the Python standard library only. Every notebook starts it in the background:

```python
import sys; sys.path.append("..")
from practice_api import start_api
BASE = start_api()            # http://127.0.0.1:8765
```

You can also run `python practice_api.py` in a terminal and open http://127.0.0.1:8765/orders/A1001 in a browser.

| Endpoint                      | What it does                                                                       |
| ----------------------------- | ---------------------------------------------------------------------------------- |
| GET /health                   | `{"status": "ok"}`                                                               |
| GET /orders/{id}              | one order, or 404                                                                  |
| GET /orders?status=&limit=    | a list of orders                                                                   |
| POST /tickets                 | create a ticket; needs `Authorization: Bearer practice-key-123`; 401 / 422 / 201 |
| GET or POST /echo             | shows what your request looked like when it arrived                                |
| GET /status/{code}            | answers with that status code                                                      |
| GET /slow?seconds=&id=        | waits, then answers (timeouts, async)                                              |
| GET /flaky?key=               | 503 twice per key, then 200 (retries)                                              |
| GET /limited?key=             | 3 calls per 2 seconds per key, then 429 with Retry-After (rate limits)             |
| GET /stats, POST /stats/reset | peak number of /slow requests running at once (semaphores)                         |

## Data (in `data/`)

| File         | Rows | What it holds                                                                                                                                                                                                                                                |
| ------------ | ---- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| orders.json  | 40   | orders with nested items, status, dates and carrier; served by the practice API                                                                                                                                                                              |
| tickets.json | 30   | support tickets as a helpdesk API returns them. Six are broken on purpose (priority `urgent!!`, an email without @, a missing body, created_at `yesterday`, ticket id `2022`, order id `order 55`), and two need tidying (`HIGH`, one tag as text) |

Synthetic data; `build-scripts/make_data.py` regenerates it.

## Notebooks

| Notebook                         | Slides | Topic                                                                               |
| -------------------------------- | ------ | ----------------------------------------------------------------------------------- |
| snippets/00_setup                | 2      | versions, the practice API, Ollama and both models                                  |
| snippets/01_http_anatomy         | 3      | one request and one response taken apart; /echo                                     |
| snippets/02_json                 | 4      | loads/dumps, types, datetime, JSON Lines                                            |
| snippets/03_first_request        | 5      | GET, .json(), params, content type                                                  |
| snippets/04_status_codes         | 6      | code families, 404 without exception, raise_for_status, a get_order helper          |
| snippets/05_post_headers         | 7      | POST JSON, Authorization header, 401/201/422, json= vs data=                        |
| snippets/06_client               | 8      | httpx.Client, default headers, connection reuse                                     |
| snippets/07_timeouts             | 9      | default 5 s, ReadTimeout, connect vs read, ConnectError                             |
| snippets/08_retries              | 10     | backoff with jitter, Retry-After, no retry for 404                                  |
| snippets/09_ollama_http          | 11, 12 | /api/chat with httpx, token counts and timing, streaming, the stream trap           |
| snippets/10_ollama_package       | 13     | /api/embed, the ollama package, errors when Ollama is off                           |
| snippets/11_public_api_keys      | 14     | GitHub's public API, rate-limit headers, keys from the environment                  |
| demo1_order_reply                | 15     | answer tickets with real order facts and gemma4:e2b over HTTP                       |
| labs/lab1_starter, lab1_solution | 16     | a robust client for the practice API, with PASS/FAIL checks                         |
| snippets/12_pydantic_models      | 17, 18 | BaseModel, conversion, defaults, nested models, extra="forbid"                      |
| snippets/13_validation_errors    | 19     | reading ValidationError, validating a whole file                                    |
| snippets/14_validators           | 20     | Field rules, field_validator, model_validator                                       |
| snippets/15_dump_schema          | 21     | model_dump, model_validate_json, TypeAdapter, JSON Schema                           |
| snippets/16_settings             | 22     | pydantic-settings with .env, SecretStr, priority, missing keys                      |
| snippets/17_pydantic_llm         | 23     | format=schema with gemma4:e2b, validation and one retry                             |
| snippets/18_async_basics         | 24, 25 | sequential vs concurrent, coroutines, await, asyncio.run, blocking                  |
| snippets/19_gather               | 26     | result order, return_exceptions, TaskGroup                                          |
| snippets/20_semaphore_timeout    | 27     | Semaphore, asyncio.timeout, gather_limited                                          |
| snippets/21_async_http           | 28     | httpx.AsyncClient, ollama.AsyncClient, asyncio.to_thread                            |
| demo2_batch_triage               | 29     | validate tickets, look up orders concurrently, triage with gemma4:e2b two at a time |
| labs/lab2_starter, lab2_solution | 30     | Pydantic + async, with PASS/FAIL checks                                             |

## Instructor check

`python run_all.py` runs every notebook (model and internet cells are skipped if Ollama is off). `python run_all.py --save` also stores the real outputs.
