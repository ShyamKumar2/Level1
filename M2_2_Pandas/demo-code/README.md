# Pandas for AI Engineering (v2): demo code

All code is in Jupyter notebooks. Each code cell starts with `# Cell n`, the number the script uses in its `[RUN: notebook, cell n]` cues; `cells n–m` means run those cells one after another. Snippet and demo notebooks have topic headings only. The lab notebooks still name their slide. Use the table below to find the notebook for each slide.

## Set up once
```
pip install pandas numpy matplotlib ollama nbclient ipykernel
ollama pull gemma4:e2b        # chat model (writes answers)
ollama pull embeddinggemma    # embedding model (turns text into vectors)
```
Open the Ollama app before running cells tagged `llm`. Those cells are shipped with empty outputs. Run `python run_all.py --save` once on your Mac to fill them with your own models' outputs.
Outputs were made with pandas 3.0; pandas 2.2 also works (text columns then show `object` instead of `str`).

## Data (all synthetic, in `data/`)
| File | Rows | What it holds |
|---|---|---|
| requests.csv | 1500 | one week of LLM API calls: user, feature, model, tokens, latency, status, cached, prompt preview |
| requests_raw.jsonl | 8 | the same kind of record as nested JSON Lines, as an API log writes it |
| models.csv | 5 | local and hosted models with example prices per 1M tokens |
| users.csv | 40 | people, teams, countries and plans (user U999 in the log is deliberately missing) |
| eval_results.csv | 192 | 24 questions x 4 models x 2 prompt versions: score, passed, latency |
| tickets.csv | 240 | support tickets of an online store: messy channel names, text, human label, priority, timestamps, CSAT |
| kb_articles.csv | 16 | help-centre articles used for embedding search |

## Notebooks
| Notebook | Slides | Topic |
|---|---|---|
| snippets/00_setup | 2 | check pandas, Ollama, both models and every data file |
| snippets/01_why_pandas_series | 3, 4 | labels vs positions, mixed types, Series creation, loc/iloc, vectorized maths, alignment |
| snippets/02_dataframes | 5 | DataFrame from dict, from a list of dicts (LLM JSON), anatomy, from a NumPy array |
| snippets/03_reading_files | 6 | read_csv options, read_json(lines=True), json_normalize, to_csv, to_json |
| snippets/04_exploration | 7 | head, sample, shape, info, describe, value_counts, nunique, isna |
| snippets/05_dtypes_memory | 8 | dtypes, category, Int64, to_datetime, to_numeric(errors="coerce") |
| snippets/06_selection | 10 | [ ], [[ ]], iloc, set_index + loc, at, reset_index |
| snippets/07_filtering | 11 | masks, & \| ~, isin, between, str.contains, query |
| snippets/08_sorting | 12 | sort_values, several keys, nlargest, rank, sort_index |
| demo1_llm_traffic | 13 | a week of LLM traffic: failures, slow requests, an unknown user, gemma4:e2b explains a table |
| labs/lab1_starter, lab1_solution | 14 | LLM evaluation leaderboard with PASS/FAIL checks |
| snippets/09_modification | 16 | new columns, assign, rename, drop, loc updates, copy and copy-on-write |
| snippets/10_transform | 17 | map, np.where, np.select, apply (column and row), cut, qcut |
| snippets/11_strings | 18 | strip/lower, word and token counts, contains, extract, masking emails, a text column |
| snippets/12_dates | 19 | .dt parts, Timedelta and SLA, date filters, resample, rolling |
| snippets/13_groupby | 21 | groupby, named agg, two keys and size, transform |
| snippets/14_pivot_crosstab | 22 | pivot_table, crosstab, margins, normalize |
| snippets/15_joins | 23 | merge, how, validate, indicator, left_on/right_on |
| snippets/16_concat_duplicates | 24 | concat rows, duplicated, drop_duplicates, concat columns |
| snippets/17_reshape | 25 | long vs wide, pivot, melt |
| snippets/18_method_chaining | 26 | step by step vs a chain, lambda in assign, pipe |
| snippets/19_plotting | 27 | bar, line and histogram charts, savefig |
| snippets/20_records_prompts | 28 | to_dict(records), JSON answers to rows, a prompt per row, few-shot examples, itertuples |
| snippets/21_llm_enrichment | 29 | gemma4:e2b classifies tickets with a JSON schema, agreement with human labels, a cache |
| snippets/22_embeddings_column | 30 | embeddinggemma vectors for a text column, a similarity table, best match columns, saving vectors + ids |
| demo2_ticket_triage | 31 | triage table: tidy, classify, match help articles, sort, draft a grounded reply, save |
| labs/lab2_starter, lab2_solution | 32 | weekly LLM cost report with PASS/FAIL checks |

## Check everything
`python run_all.py` runs every notebook. Without Ollama it skips the `llm` cells and checks the rest.
Notebooks write their files into `outputs/` folders, which run_all.py deletes afterwards.
