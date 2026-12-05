# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings (each match has groups: rule_id and title)
- [x] Store each match's start position and extract rule_id and title from groups
- [x] For each rule, calculate where its text starts (end of heading line) and ends (start of next heading, or end of document)
- [x] Extract the text slice, strip whitespace
- [x] Build the full_content string as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: rule_id, title, text, full_content

**Why this approach:** `finditer()` gives us both the matched heading and its position in the text. We can use positions to slice out each rule's body without overlapping.

---

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embedding = embed_question(question)` to get the query vector
- [x] Call `collection = open_collection()` to get the ChromaDB collection
- [x] Query with `collection.query(query_embeddings=[embedding], n_results=TOP_K, include=["metadatas", "distances"])`
- [x] Extract the results: ids, distances, and metadatas from the query response
- [x] For each result (up to TOP_K), build a passage dict:
  - Extract rule_id, title, text, source from metadata
  - Calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- [x] Return the list of passage dicts (already sorted best-first by ChromaDB)

**Why this approach:** ChromaDB's `query()` method returns results sorted by distance (closest first). We just need to transform distances to scores and package metadata into our expected format.

---

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build a set of rule IDs that the search found: `found = {p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- [x] Iterate through the reply's IDs in order, keeping only those in `found` set
- [x] Use a set to track which IDs we've already added (for deduplication)
- [x] Return the filtered, deduplicated list in reply order

**Why this approach:** A set for found IDs gives O(1) lookup. Iterating reply IDs in order preserves "first mention" ordering. A second set tracks what we've added to avoid duplicates.

---

## Testing After Each Step

After Step 1:
- Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules`
- Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text`

After Step 2:
- Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first`
- Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields`

After Step 3:
- Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept`
- Run `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source`

Final verification:
- Run all tests: `uv run pytest tests/test_module2.py`
- Build index: `uv run build_index.py`
- CLI tests with real Gemini
- Code quality: `uv run check.py`

---

## Technical Notes

**ChromaDB query response structure:** The `query()` method returns a dict with keys `ids`, `distances`, `metadatas`, each containing a list of lists (outer list = number of queries, inner list = results per query). Since we query with one embedding, we access `[0]` to get the first query's results.

**Score calculation:** Cosine distance is in [0, 2] (0 = identical vectors, 2 = opposite). Score = 1 - distance maps this to [1, -1], so we clamp to [0, 1] using `max(0, min(1, ...))`.

**Rule boundaries:** A rule's text runs from the character after its heading's newline to the character before the next heading's start (or to end of text). We use match positions from `finditer()` to calculate these boundaries.
