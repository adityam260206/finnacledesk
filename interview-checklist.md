# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. The architecture of module is first there is a request by a client, then it goes into the guardrails, then there is a ai agent brain which sends replies and a knowledge base which it refers from. Also there is a MCP connector for rule bases. In module 2 we have used architecture of chromadb and vector databse for RAG agent.
2. The handbook has the set of rules. The RAG model uses the set of rules and chunks it, stores it using ChromaDB vector database. Before that it applies the chunking. The chunking we have applied is followed for the start and end of each rule. Then using cosine similarity, that is the vectors with lesser internal angle suit the best response, top K samples are selected, and provided by the agent. The agent does this by selection and also the percentage of evidence and dependence is also shown using LangSmith api key.
3. In this module, we aded a tool for private data called getmyexpenseclaims, the architechure has a MCP server which is built with fastmcp and gives tools to ai model. The MCP runtime opens a fresh connection for each message and passes the identity in the request's field. The tool reads CSV files directly and returns filtered results. We did not add caching layer because the CSV approach is simple, stateless, and matches the existing handbook search pattern.


4. The process is termed a throttling, in which the model continously tries but it finally fails to give the correct answer. After 3 tries it says that it cant. The reasons behind this can be the exhaution of credits or RBAC (Role Based Access) in which not all questions asks by everyone are answered in the same way by the agent. Some of them are out of organization or protected, so the responses are blocked.

5.The claims tool uses stict data privacy at the architecture level. It accepts zero inputs, so the AI model has no way to specify an employee_id in the tool's arguments. If a request arrives with no asker_id in the metadata, the tool immediately raises ValueError("No asker_id in request metadata") before reading any data. This guarantees an employee can only see their own claims, regardless of how they phrase their question.

6. The claims tool reads the CSV with Python's csv.DictReader, filters rows where employee_id matches the asker, converts the amount field from string to integer for financial calculations, and sorts by submitted_on descending using Python's list sort() with a lambda key function. In Module 4, the duplicate detection uses a set of (vendor, date) tuples built once from earlier claims. Each vendor name is normalized by stripping spaces, collapsing multiple spaces to one, and converting to uppercase, so "Cafe  Aroma" matches "CAFE AROMA". This makes each duplicate check O(1) lookup instead of scanning through all claims.

7. A typical handbook search query in Module 2 uses about 1,500 input tokens and 200 output tokens with Gemini Flash, costing roughly ₹0.02 per answer and taking 2-3 seconds. Module 3b's agent needs 2-3 AI calls per request because it searches the handbook, then calls tools, then generates the final reply. Module 4's claim decision runs in pure Python with zero AI calls and completes in under 0.01 seconds, which is why we keep money decisions out of the AI. The integration test for RC-14 showed 1,534 total tokens across both steps (reading receipt + filing claim) and completed in 3.98 seconds.

8. I built the decide_claim() function in Module 4, which implements three financial rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicates) in pure Python with no AI calls. The given files included claim_decision.py which calls my function, receipt_reader.py for Gemini OCR, and the locked test suite. I followed Kiro's G.U.I.D.E. workflow documented in guide-docs/: requirements with 5 verification questions, execution plan, 12-step code generation plan, and full test report. All 11 module tests passed, plus 43 total tests including earlier modules. The commit is tagged as "Module 4: deciding a claim in code" (commit 519acae). One key design choice was using a set for duplicate detection rather than a list, because set lookup is O(1) while list scanning would be O(n).
