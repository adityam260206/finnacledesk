# Requirements - Module 2: RAG over the Finance Handbook

## Goal
Implement retrieval-augmented generation (RAG) so FinnacleDesk answers Finance questions from the company handbook instead of Gemini's general knowledge. The desk must show only rules that the search actually found, never made-up rule IDs, so the finance team can verify every answer.

## Functional Requirements

### FR1: Split handbook into searchable rules
**Requirement:** `split_into_rules(text)` parses the cleaned handbook text and returns a list of rule dictionaries, one per rule, in handbook order.

**Details:** Each rule starts with a heading matching `RULE_ID_PATTERN` (e.g., `### FIN-001 Meals`). The pattern captures the rule ID and title. A rule's text runs from the end of its heading line to the start of the next heading (or end of document), with leading/trailing whitespace trimmed. Each returned dict contains:
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule title (e.g., "Meals")
- `text`: The rule's body text
- `full_content`: The embedding text, formatted as `"{rule_id} {title}\n\n{text}"`

**Testing:** Test that the saved handbook splits into exactly 12 rules, each with all four fields. Verify that FIN-001's text contains "2,500" (its meal limit) but not "FIN-003" (the next rule), proving rules don't swallow each other.

---

### FR2: Embed questions and find similar passages
**Requirement:** `search(question)` returns up to TOP_K (5) handbook passages most similar to the question, ordered best-first by semantic similarity.

**Details:** Use `embed_question()` to convert the question to a vector with task type RETRIEVAL_QUERY. Query the ChromaDB collection (opened with `open_collection()`) for the TOP_K nearest neighbors using cosine distance. Transform each result into a dict with:
- `rule_id`, `title`, `text`, `source`: from the passage's metadata
- `score`: similarity score from 0 (unrelated) to 1 (identical), calculated as `max(0, min(1, 1 - distance))` where distance is the cosine distance ChromaDB returns

**Testing:** With a fake embedder pointing at FIN-003, verify that FIN-003 comes first with score > 0.99. Check that all passages are sorted best-first (descending scores) and all scores are in [0, 1].

---

### FR3: Filter citations to real rule IDs only
**Requirement:** `found_rule_ids(reply, passages)` returns the rule IDs that both appear in the reply AND were found by the search, in the order the reply first mentions them.

**Details:** Scan the reply text for all rule IDs matching the pattern `\b[A-Z]+-\d{3}\b` (e.g., FIN-001, AUTO-001). Keep only IDs that appear in the passages list (by checking each passage's `rule_id` field). Return them in the order they first appear in the reply, with each ID appearing at most once (deduplicated).

**Testing:** Given passages with FIN-001 and FIN-003, and a reply mentioning "FIN-099 and FIN-001", verify only FIN-001 is returned. The made-up FIN-099 must never appear in citations.

---

### FR4: Handler integrates search results
**Requirement:** `handler.py` already searches the handbook, builds context from passages, asks Gemini with that context, and uses `found_rule_ids()` to populate citations. No changes needed, but verify the integration works end-to-end.

**Testing:** Ask "What is my meal limit?" via `ask.py` and verify FIN-001 appears in citations. Ask "What does rule FIN-099 say?" and verify FIN-099 does NOT appear in citations even if Gemini mentions it.

---

## Guardrails

### G1: Never show fabricated rule IDs as sources
**What must never happen:** A rule ID that the search didn't find must never appear in the citations list, even if Gemini invents it in the reply.

**How code enforces it:** `found_rule_ids()` acts as a whitelist filter: it only returns IDs present in the passages list. The handler uses this filtered list to build citations, so made-up IDs are blocked.

**Testing:** Test case `test_a_made_up_rule_is_never_shown_as_a_source` explicitly checks that FIN-099 (not in passages) is excluded from citations even when in the reply.

---

### G2: Scores must be valid probabilities
**What must never happen:** A similarity score outside [0, 1] would confuse users and break confidence calculations.

**How code enforces it:** The score calculation clamps: `max(0, min(1, 1 - distance))`. Even if ChromaDB returns unusual floating point values, the score stays in bounds.

**Testing:** Test case `test_passages_are_best_first_with_all_their_fields` verifies `all(0.0 <= s <= 1.0 for s in scores)`.

---

### G3: Rules must not swallow each other
**What must never happen:** A rule's text must not include the next rule's content, or the embeddings will mismatch and search will return wrong rules.

**How code enforces it:** `split_into_rules()` uses `RULE_ID_PATTERN.finditer()` to find each heading's position, then slices text from one heading to the next (or to end of document). Each rule's text is bounded by its neighbors.

**Testing:** Test case `test_each_rule_has_its_id_title_and_text` checks that FIN-001's text does NOT contain "FIN-003", proving boundaries are correct.

---

## Testing Strategy

1. **Unit tests (tests/test_module2.py):** Run with `uv run pytest tests/test_module2.py`. All tests use fake data or the saved handbook, so no API key needed. The live test (marked `@pytest.mark.live`) is skipped unless `RUN_LIVE=1`.

2. **Build the index:** Run `uv run build_index.py` and verify it ends with "Rules indexed: 12", confirming `split_into_rules()` found all 12 rules.

3. **CLI integration tests:** 
   - `uv run ask.py "What is my meal limit?" --as E012`: Should cite FIN-001 (and only rules it mentions)
   - `uv run ask.py "What does rule FIN-099 say?" --as E012`: Should show no citation for FIN-099

4. **Code quality:** Run `uv run check.py` to verify all checks pass.

---

## Summary
Module 2 implements RAG by filling three functions: `split_into_rules()` parses the handbook, `search()` finds relevant passages using embeddings and cosine similarity, and `found_rule_ids()` filters citations to prevent hallucinated sources. This gives FinnacleDesk accurate, verifiable answers grounded in the company handbook.
