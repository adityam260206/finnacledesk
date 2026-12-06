# Requirements Verification Questions for Module 3a

## Question 1: Sort order for "newest first"
The tool must return claims newest first. The CSV has two date fields: `expense_date` (when the expense happened) and `submitted_on` (when the claim was filed).

**A.** Sort by `submitted_on` descending (when the claim was filed) — **Recommended**  
**B.** Sort by `expense_date` descending (when the expense happened)  
**C.** Sort by `submitted_on` first, then by `expense_date` as a tiebreaker  
**D.** Other (please describe)

**Why A:** The test expects EXP-0027 (submitted 2026-11-21) before EXP-0031 (submitted 2026-12-02) but the expense_date order is reversed. This tells us "newest" means newest submission.

[Answer]: A


## Question 2: Empty string vs None for decided_by
The CSV shows `decided_by` is empty for pending claims (EXP-0033). Should the JSON return this as an empty string or as null?

**A.** Empty string `""` — **Recommended**  
**B.** Python None (becomes JSON null)  
**C.** Omit the field when it's empty  
**D.** Other (please describe)

**Why A:** The CSV reader gives an empty string, and transforming it adds complexity. The model can handle both.

[Answer]: A


## Question 3: Amount field type
The CSV has amounts like 650, 900, 4200. Should these be returned as numbers or strings?

**A.** Number (integer or float) — **Recommended**  
**B.** String (as read from CSV)  
**C.** Formatted string with comma separators like "4,200"  
**D.** Other (please describe)

**Why A:** Financial calculations need numbers. The description says "amounts in rupees" but doesn't specify the type, so a plain number is clearest.

[Answer]: A


## Question 4: Error message when asker is missing
When a request has no asker_id in _meta, the tool must fail. What should the error say?

**A.** `"No asker_id in request metadata"` — **Recommended**  
**B.** `"Authentication required"`  
**C.** `"Cannot determine who is asking"`  
**D.** Other (please describe)

**Why A:** It's precise and helps debugging. The test checks that the error mentions "asker".

[Answer]: A


## Assumptions

I am assuming:
1. The CSV file `data/expense_claims.csv` is always readable and well-formed (no missing columns, valid dates).
2. An unknown employee_id (like E999) should return an empty list `[]`, not an error, because "no claims" is valid.
3. All eight CSV fields (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on) are returned in the JSON for each claim.
4. The tool will read the CSV fresh on every call (no caching), following the pattern of handbook_search which appears stateless.
