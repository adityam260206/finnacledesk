# Requirement Verification Questions - Module 2

## Q1: Handling malformed handbook content
If the handbook text has a rule heading without proper formatting (missing bold markers or unusual spacing), should `split_into_rules()` skip it or handle it gracefully?

**Options:**
A. Skip malformed headings entirely  
B. Try to parse them anyway using the RULE_ID_PATTERN  
C. Raise an error and stop processing  
D. Other (please describe)

**Recommended:** B - The given `RULE_ID_PATTERN` is robust and will only match properly formatted headings after `clean_markdown()` runs, so we trust it.

**Reason:** The cleaning function already normalizes the format, so we just match what RULE_ID_PATTERN finds.

[Answer]: B

---

## Q2: Score clamping for search results
If ChromaDB returns a negative distance (which shouldn't happen with cosine distance, but could due to floating point), should we clamp the score to [0, 1]?

**Options:**
A. Clamp to [0, 1] using max(0, min(1, score))  
B. Raise an error if score is out of bounds  
C. Leave the score as-is  
D. Other (please describe)

**Recommended:** A - Defensive: clamp to the valid range to handle any floating point quirks.

**Reason:** The requirement says "kept between 0 and 1" explicitly, so clamping ensures we meet it.

[Answer]: A

---

## Q3: Multiple mentions of the same rule ID in reply
If the reply says "Per FIN-001... and later FIN-001 again", should `found_rule_ids()` include FIN-001 once or twice?

**Options:**
A. Include each rule ID only once (deduplicate)  
B. Include it every time it appears  
C. Include it once, but remember the first position  
D. Other (please describe)

**Recommended:** A - Return each rule ID once, ordered by its first appearance.

**Reason:** The docstring says "in the order the reply first names them", which implies first occurrence only.

[Answer]: A

---

## Q4: Case sensitivity for rule IDs in found_rule_ids()
Should `found_rule_ids()` match rule IDs case-insensitively (fin-001 vs FIN-001)?

**Options:**
A. Case-insensitive matching (fin-001 matches FIN-001)  
B. Case-sensitive matching (exact match only)  
C. Normalize to uppercase before matching  
D. Other (please describe)

**Recommended:** B - Case-sensitive. The pattern is `[A-Z]+-\d{3}` (uppercase letters), and Gemini will cite them as written in the passages.

**Reason:** The RULE_ID pattern and all handbook rules use uppercase, so case-sensitive matching is correct.

[Answer]: B

---

## Q5: What if search finds fewer than TOP_K passages?
If the handbook has fewer than TOP_K rules, or ChromaDB returns fewer results, should `search()` return what it finds or pad to TOP_K?

**Options:**
A. Return all results found (may be less than TOP_K)  
B. Pad with empty passages to reach TOP_K  
C. Raise an error if fewer than TOP_K  
D. Other (please describe)

**Recommended:** A - Return what's found. ChromaDB's query() already limits to n_results=TOP_K at most.

**Reason:** The docstring says "TOP_K closest passages" (up to TOP_K, not exactly TOP_K).

[Answer]: A

---

## Q6: Order of passages in search results
ChromaDB returns results sorted by distance (closest first). Should we preserve this order or re-sort?

**Options:**
A. Keep ChromaDB's order (already best-first by distance)  
B. Re-sort by score descending  
C. Sort by rule ID alphabetically  
D. Other (please describe)

**Recommended:** A - ChromaDB already returns them best-first, so we just convert distances to scores.

**Reason:** The requirement says "best first" and ChromaDB query() does this automatically.

[Answer]: A

---

## Assumptions

1. **Handbook structure is consistent:** Each rule starts with a heading matching RULE_ID_PATTERN and continues until the next heading or end of document.

2. **ChromaDB returns valid distances:** Cosine distance is in [0, 2] normally, so 1 - distance gives us scores in [-1, 1], but we'll clamp to [0, 1] as required.

3. **Gemini cites rule IDs as written:** When given "FIN-001 Meals", Gemini will cite it as "FIN-001" (uppercase), so our regex RULE_ID in handbook_search.py will find them.

4. **No partial rule IDs:** The reply won't contain things like "FIN-01" or "FINANCE-001" that shouldn't match.

5. **Search passages have all required fields:** ChromaDB metadata will include rule_id, title, text, and source as we stored them.
