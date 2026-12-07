# NumPy for AI Engineering (v2): demo code

All code is in Jupyter notebooks. Each code cell starts with `# Cell n`, the number the script uses in its `[RUN: notebook, cell n]` cues; `cells n–m` means run those cells one after another. Snippet and demo notebooks have topic headings only. The lab notebooks still name their slide. Use the table below to find the notebook for each slide.

## Set up once
```
pip install numpy ollama nbclient ipykernel
ollama pull gemma4:e2b        # chat model (writes answers)
ollama pull embeddinggemma    # embedding model (turns text into vectors)
```
Open the Ollama app before running cells tagged `llm`. Those cells are shipped with empty outputs. Run `python run_all.py --save` once on your Mac to fill them with your own models' outputs.

## Notebooks
| Notebook | Slides | Topic |
|---|---|---|
| snippets/00_ollama_setup | 2 | check NumPy, Ollama and both models |
| snippets/01_array_creation | 3, 4 | list vs array, speed, np.array, zeros/ones/full, arange/linspace, eye |
| snippets/02_shape_dtype | 5 | shape, ndim, size, dtype, float32 memory, astype, uint8 overflow |
| snippets/03_random | 6 | default_rng and seeds, normal weights, integers, choice, train/test split |
| snippets/04_indexing_slicing | 7 | 1-D and 2-D indexing and slicing |
| snippets/05_views_copies | 8 | views, .copy(), np.shares_memory |
| snippets/06_masks_fancy | 9 | boolean masks, & and \|, np.where, index arrays |
| snippets/07_reshaping | 11 | reshape, -1, flatten/ravel, .T, newaxis, squeeze |
| snippets/08_combining | 12 | concatenate, stack, hstack/vstack, array_split |
| demo1_image_arrays | 13 | an image as an array: draw, crop, flip, mask, noise, batch |
| labs/lab1_starter, lab1_solution | 14 | Part 1 lab with PASS/FAIL checks |
| snippets/09_vectorization | 16 | loop vs vectorized ReLU, ufuncs, sigmoid, MSE |
| snippets/10_arithmetic | 17 | LLM API cost maths, clip, round, a shape error |
| snippets/11_aggregation_axis | 18 | sum/mean/argmax with axis, keepdims, nan, cumsum |
| snippets/12_broadcasting | 20, 21 | the broadcasting rule, standardize, softmax, temperature |
| snippets/13_linear_algebra | 22 | dot, @, a neural-network layer, norm |
| snippets/14_linear_regression | 23 | predict, MSE, gradient descent, np.polyfit |
| snippets/15_sorting_topk | 24 | sort, argsort, top-k, argpartition |
| snippets/16_embeddings_cosine | 25 | cosine similarity, real embeddings from embeddinggemma |
| snippets/17_save_load | 26 | .npy, .npz, savetxt, an embedding cache |
| demo2_semantic_search | 27 | semantic search + a mini RAG answer from gemma4:e2b |
| labs/lab2_starter, lab2_solution | 28 | Part 2 lab with PASS/FAIL checks |

## Check everything
`python run_all.py` runs every notebook. Without Ollama it skips the `llm` cells and checks the rest.
Notebooks write their files into `outputs/` folders, which run_all.py deletes afterwards.
