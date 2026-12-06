# Execution Plan - Module 2: RAG over the Finance Handbook

## Files to Change (in order)

### 1. `build_index.py`
**Function:** `split_into_rules(text)`
**Current state:** Raises `NotImplementedError`
**Change:** Implement the rule-splitting logic using `RULE_ID_PATTERN.finditer()` to locate each rule heading, then extract rule_id, title, and text for each match. Return a list of dicts with rule_id, title, text, and full_content.

**Why first:** The index build depends on this. We need to split rules before we can test the search.

---

### 2. `handbook_search.py`
**Function:** `search(question)`
**Current state:** Raises `NotImplementedError`
**Change:** Call `embed_question(question)` to get the query vector, then `open_collection()` to get the ChromaDB collection. Query with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`. Transform results into passage dicts with rule_id, title, text, source (from metadata) and score (1 - distance, clamped to [0, 1]).

**Why second:** This is the core RAG retrieval. Must work before we can test citation filtering.

---

### 3. `handbook_search.py`
**Function:** `found_rule_ids(reply, passages)`
**Current state:** Raises `NotImplementedError`
**Change:** Use the RULE_ID regex to find all rule IDs in the reply. Build a set of rule IDs from passages. Filter reply IDs to keep only those in passages, preserving order and deduplicating.

**Why third:** Depends on search() working (needs passages). This is the final filter that prevents hallucinated citations.

---

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py`
   - Verifies split_into_rules() finds 12 rules with correct structure
   - Verifies search() returns best-first passages with scores in [0, 1]
   - Verifies found_rule_ids() filters out made-up IDs

2. **Build index:** `uv run build_index.py`
   - Should complete with "Rules indexed: 12"

3. **CLI integration:** 
   - `uv run ask.py "What is my meal limit?" --as E012` (should cite FIN-001)
   - `uv run ask.py "What does rule FIN-099 say?" --as E012` (should NOT cite FIN-099)

4. **Code quality:** `uv run check.py`

---

## What We Will NOT Do

- **No changes to given helpers:** `open_collection()` and `embed_question()` in handbook_search.py stay as-is
- **No changes to build/embed/store logic:** The download, `clean_markdown()`, `embed_passages()`, and `build_index()` in build_index.py stay as-is
- **No changes to handler:** handler.py already integrates the search correctly
- **No changes to UI or server:** main.py and ui/ are untouched
- **No changes to locked tests:** tests/test_module2.py is read-only
- **No new dependencies:** chromadb stays at 1.5.9 as pinned

---

## Work Units

This is **one unit of work** with three closely related functions:
1. Split the handbook (build_index.py)
2. Search for passages (handbook_search.py)
3. Filter citations (handbook_search.py)

All three functions are small (10-20 lines each) and work together to implement RAG. They'll be completed in a single implementation pass.
