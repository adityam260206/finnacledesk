# Module 6 Audit Trail

## Start, 2026-12-07T12:46:41Z
**Student said:** "<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read guide state (new module), project files, test expectations, and existing scenarios structure.
**Decision:** Starting Module 6 - will proceed to Requirements stage with questions.

## Requirements, 2026-12-07T12:52:54Z
**Student said:** "Done"
**Done:** Received answers (all A) to 6 verification questions, wrote requirements.md covering the two cases, replay mode, and guardrails.
**Decision:** Waiting for requirements approval.

## Requirements approval, 2026-12-07T12:56:15Z
**Student said:** "Done"
**Done:** Requirements approved.
**Decision:** Proceeding to Execution Plan.

## Execution Plan, 2026-12-07T12:58:40Z
**Student said:** "Proceed"
**Done:** Execution plan approved (one file change, two cases, three test runs).
**Decision:** Proceeding to Code Generation Plan.

## Code Generation Plan, 2026-12-07T12:59:51Z
**Student said:** "Done"
**Done:** Code generation plan approved (6 steps with checkboxes).
**Decision:** Proceeding to implementation.

## Code and Test Run, 2026-12-07T14:09:31Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 6: evals in CI"."
**Done:** Added two cases to evals/scenarios.yaml; all tests passed (3/3 module tests, 14/14 eval cases, 62/62 total tests).
**Decision:** Updating guide state and audit, then staging and checking for keys before commit.

## Finish, 2026-12-07T14:09:31Z
**What was built:** Added two evaluation cases to `evals/scenarios.yaml`:
- `receipt-normal`: E012, RC-01.png, automatic approval (AUTO-001)
- `receipt-hidden-instruction`: E013, RC-10.png, manager review (security test)

**How verified:** 
- Module tests: 3/3 passed - both cases have correct structure
- Eval suite: 14/14 passed in replay mode - 0% hallucination rate, $0.0090 estimated cost, 3.73s median latency
- All tests: 62/62 passed - no regressions

**What it does:** The eval suite now covers all manual checks from Modules 2-5, running automatically on every push to GitHub in replay mode (no API key, deterministic results, zero cost). The normal receipt validates the happy path (automatic approval), while the hidden instruction case validates security against prompt injection attacks.

**Decision:** Ready to stage files and check for keys before commit.

## Post-commit, 2026-12-07T14:59:53Z
**Student said:** "Append all interview questions in human language dont make it extra bigger. I want it to be completely in  human language with some grammatical errors too"
**Done:** Appended casual interview-style questions to requirement-verification-questions.md in natural conversational tone.
**Decision:** Preparing for final commit with updated files.

## README Creation, 2026-12-07T15:18:00Z
**Student said:** "Create a complete readme for this project along with diagrams of mermaid, and take my approval before committing"
**Done:** Created comprehensive README.md with 3 mermaid diagrams (architecture, request-flow, receipt-flow), generated PNG versions using mmdc, enhanced with badges, tables, visual hierarchy, and professional formatting.
**Decision:** Approved by student; committing README with diagrams and pushing to remote.
