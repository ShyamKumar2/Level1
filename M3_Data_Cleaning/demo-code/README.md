# Data Cleaning for AI Engineering: demo code

All code is in Jupyter notebooks. Each code cell starts with `# Cell n`, the number the script uses in its `[RUN: notebook, cell n]` cues; `cells n–m` means run those cells one after another. Snippet and demo notebooks have topic headings only. The lab notebooks still name their slide. Use the table below to find the notebook for each slide.

## Set up once
```
pip install pandas numpy pyarrow pydantic ollama kagglehub nbclient ipykernel
ollama pull gemma4:e2b        # chat model (writes answers)
ollama pull embeddinggemma    # embedding model (turns text into vectors)
```
Open the Ollama app before running cells tagged `llm`. Those cells are shipped with empty outputs. Run `python run_all.py --save` once on your Mac to fill them with your own models' outputs.
Outputs were made with pandas 3.0 and pyarrow 26; pandas 2.2 also works (text columns then show `object` instead of `str`).

## The Kaggle dataset (Lab 2)
Netflix Movies and TV Shows, Kaggle `shivamb/netflix-shows`, licence CC0 (public domain).
1. Make a free account on kaggle.com.
2. Settings → API → Create New Token. This downloads `kaggle.json`.
3. Mac: `mkdir -p ~/.kaggle && mv ~/Downloads/kaggle.json ~/.kaggle/`
4. `pip install kagglehub` (or the CLI: `pip install kaggle`, then `kaggle datasets download -d shivamb/netflix-shows --unzip`).

The notebooks call `kagglehub.dataset_download("shivamb/netflix-shows")` and fall back to `data/kaggle/netflix_titles.csv` when there is no token or no internet. The bundled copy is the 2021 snapshot published by TidyTuesday (7,787 rows, same columns); Kaggle's latest file has about 8,800 rows. The lab checks work with both.

## Data (in `data/`)
| File | Rows | What it holds, and the problems planted in it |
|---|---|---|
| tickets_export.csv | 320 | helpdesk export of an online store: 3 date formats, £ and commas in money, "-" / "-1" / "n/a" placeholders, CSAT 0 = no answer, 16 channel spellings, messy categories, 10 yes/no spellings, HTML in text, 12 exact duplicates, 8 double submissions, impossible response times |
| tickets_true_labels.csv | 308 | answer key for the missing categories (Demo 1 only) |
| requests_log.jsonl | 1,226 lines | one week of LLM API calls, nested JSON: 3 broken lines, a blank line, 25 retries with the same id, model names in mixed case, missing latency on timeouts, negative tokens, impossible latencies, missing feature |
| models.csv | 3 | example prices per 1M tokens |
| feedback_eu.csv | 40 | European Excel export: Windows-1252 encoding, `;` separator, decimal comma, dot for thousands |
| bad_rows.csv | 5 | rows with too many fields |
| kb_pages.jsonl | 22 | scraped help-centre pages: HTML, menus, cookie banner, emails and phone numbers, utm copies, old near-duplicate copies, empty and "Page not found" pages |
| eval_set_raw.csv | 130 | evaluation questions: duplicates, near-duplicates, missing answers, messy labels, 2 date formats, a "test" row |
| kaggle/netflix_titles.csv | 7,787 | real data from Kaggle (CC0) |

All files except the Netflix one are synthetic; `build-scripts/make_data.py` regenerates them.

## Notebooks
| Notebook | Slides | Topic |
|---|---|---|
| snippets/00_setup | 2 | check pandas, pyarrow, Ollama, both models, the data files, the Kaggle download |
| snippets/01_quality_audit | 3, 4 | why cleaning changes results; info, isna, value_counts, duplicated; a quality_report function |
| snippets/02_missing_kinds | 5 | NaN, <NA>, NaT; read_csv defaults; na_values; sentinel values |
| snippets/03_missing_find | 6 | counts and percentages, rows with gaps, is the gap random? |
| snippets/04_missing_handle | 7 | dropna subset/thresh, fillna with a dict, flag + fill, ffill and interpolate |
| snippets/05_group_fill | 8 | groupby + transform median fill; dropna=False for missing keys |
| snippets/06_type_coercion | 10 | money to numbers, what errors="coerce" hides, yes/no to boolean, the dayfirst trap, convert_dtypes |
| snippets/07_text_labels | 11 | strip/lower/squeeze, Unicode NFKC, mapping spellings, an allowed list, Categorical |
| snippets/08_duplicates | 12 | exact, key and normalised duplicates |
| snippets/09_outliers_rules | 13 | describe and quantiles, the IQR rule, business rules with mask, clip |
| demo1_ticket_export | 14 | the whole ticket export cleaned; gemma4:e2b fills missing categories; saved to Parquet |
| labs/lab1_starter, lab1_solution | 15 | clean an LLM evaluation set, with PASS/FAIL checks |
| snippets/10_groupby_keys | 17 | two keys, as_index, size vs count, dropna and observed |
| snippets/11_aggregation | 18 | named aggregation, a p95 function, error rate, a report table |
| snippets/12_transform_filter | 19 | shares with transform, z-score per group, rank, latest per user, filter |
| snippets/13_time_grouping | 20 | pd.Grouper per day, pivot_table, resample for empty hours |
| snippets/14_csv_in_depth | 22 | encodings, sep/decimal/thousands, bad lines, chunks, utf-8-sig |
| snippets/15_json_jsonl | 23 | JSON Lines, broken lines, json_normalize, explode, record_path/meta |
| snippets/16_parquet | 24 | types kept, columns and filters, partitions, compression |
| snippets/17_formats_compare | 25 | 200,000 rows as CSV, JSON Lines and Parquet: size, speed, types |
| snippets/18_validation | 26 | rules as code, must-pass rules, Pydantic for LLM output rows |
| snippets/19_text_for_llm | 27 | HTML to text, PII masking, dropping useless pages, token estimates |
| snippets/20_near_duplicates | 28 | hashes for exact copies, embeddinggemma for near-duplicates |
| snippets/21_llm_extraction | 29 | gemma4:e2b extracts fields with a schema, a cache, rule checks, regex first |
| snippets/22_cleaning_pipeline | 30 | step functions, a logging decorator, pipe, idempotence, saving |
| demo2_llm_logs | 31 | raw JSON Lines log → clean rows → cost → daily report → partitioned Parquet; gemma4:e2b summary |
| labs/lab2_starter, lab2_solution | 32 | clean the Kaggle Netflix dataset, with PASS/FAIL checks; embeddinggemma bonus |

## Check everything
`python run_all.py` runs every notebook. Without Ollama it skips the `llm` cells and checks the rest (29/29 run cleanly either way).
Notebooks write their files into `outputs/` folders, which run_all.py deletes afterwards.

The ticket and help-centre data are the same kind the course capstone (ShopAssist, see capstone/capstone-plan.md in the project files) uses; nothing else here depends on the capstone.
