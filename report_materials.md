# Phase 2 report material — TruthLens (FINAL)

GitHub: https://github.com/nayakvedh-ai/TruthLens-FINAL

## Three demonstration queries and proof / chaining trees

Trees below describe the exact query and evidence expected from the local `knowledge.md`. Run the app and capture its live JSON trace for the final screenshots. “NO” means no supported fact was found; it is not a claim that the real world proposition is false.

### Query 1 — What are the library timings?

**Contradiction/proof tree (YES):**
```
Goal: answer(library_hours)
└─ match local fact in Library
   └─ “Library timings: 8:30 AM to 6:00 PM, Monday to Saturday...” [supports]
Result: YES — supported by KB
```
**Forward chaining:** `query_topic=library hours` + `fact_topic=library timings` → substitute `{topic: library, requested: timings}` → derive hours statement.

**Backward chaining:** `answer(library_hours)` → subgoal `exists KB fact for library hours?` → substitution `{section: Library, fact: timings}` → proved.

### Query 2 — What is the minimum attendance required?

**Contradiction/proof tree (YES):**
```
Goal: answer(minimum_attendance)
└─ match local fact in Attendance and exam rules
   └─ “Minimum attendance ... 75% in each subject.” [supports]
Result: YES — supported by KB
```
**Forward chaining:** `query_topic=minimum attendance` + attendance fact → `{topic: attendance, threshold: 75%}` → derive requirement.

**Backward chaining:** `answer(minimum_attendance)` → `find attendance threshold fact?` → `{section: Attendance and exam rules, value: 75%}` → proved.

### Query 3 — What is the hostel mess menu on Sunday?

**Contradiction/proof tree (NO):**
```
Goal: answer(hostel_mess_menu_sunday)
├─ hostel-related fact exists [does not address menu]
└─ menu/day fact exists? NO
Result: NO — “I don't have that information in the local knowledge base...”
```
**Forward chaining:** `{topic: hostel, requested: menu + Sunday}` → available hostel facts do not match both requested attributes → no answer rule fires → abstain.

**Backward chaining:** `answer(hostel_mess_menu_sunday)` → subgoal `find hostel menu fact for Sunday` → substitution `{fact: none}` → unproved / NO.

## Comparison without and with an API

| Criterion | Phase 1 (API-based LLM) | Phase 2 (offline local reasoner) |
|---|---|---|
| Correct answers | TODO: evaluate identical queries and count | TODO: evaluate identical queries and count |
| Different wording | Flexible natural-language paraphrase | Fixed wording derived from matched KB facts |
| Made-up answers | Possible; measure and cite examples | No generative model; unsupported queries abstain, but retrieval matching still needs validation |
| Why | Probabilistic generation can add unsupported detail | Deterministic local fact retrieval limits output to KB bullets |
| Response time | TODO: measure under same device/network | TODO: record local `/api/chat` latency over the same trials |
| Cost | API usage may incur provider charges | No per-query provider cost; local computer cost remains |
| Offline use | Requires network/provider availability | Runs locally without internet after dependencies are installed |

**Half-page discussion (revise with measured results):** Phase 1 uses a hosted language model to create fluent answers and judge claims. This can handle varied phrasing, but it depends on the network and an API credential, adds response time and usage cost, and may produce details that do not appear in the college knowledge file. Phase 2 uses deterministic retrieval over local knowledge-base bullets. It returns the matched fact and exposes which terms and fact supported the answer. If it cannot find a sufficiently close fact, it says that it does not know. That improves traceability and allows offline operation, although its wording is less flexible and its term-matching rules can miss paraphrases or select a superficially similar fact. Neither implementation can guarantee that a supplied fact is true: the college KB contains sample and placeholder information that must be checked against official sources. For a fair comparison, submit the same ten queries to both versions on the same machine, repeat timed queries several times, record the median latency, mark correctness against cited official sources, and count unsupported claims. Insert actual counts and examples before presenting the report.

## Ten-query evaluation table

| # | Query | Correct answer (cite source) | Phase 1 answer | Phase 2 answer | Better bot and reason |
|---:|---|---|---|---|---|
| 1 | What are the library timings? | 8:30 AM–6:00 PM, Mon–Sat (KB; validate official source) | TODO | TODO | TODO |
| 2 | How many books can I borrow and for how long? | Up to 3 for 14 days (validate source) | TODO | TODO | TODO |
| 3 | What is the minimum attendance for SEE? | 75% in each subject (validate source) | TODO | TODO | TODO |
| 4 | What are the admission office hours? | 9 AM–4 PM, Mon–Fri (validate source) | TODO | TODO | TODO |
| 5 | What is the hostel mess menu on Sunday? | Not stated in the KB; correct bot should abstain | TODO | TODO | TODO |
| 6 | What is the late library-book fine? | Rs. 2/day/book (validate source) | TODO | TODO | TODO |
| 7 | When is the fee payment last date this semester? | Not stated; circular needed | TODO | TODO | TODO |
| 8 | Which programs are offered? | ISE, CSE, ECE, ME, CE (validate source) | TODO | TODO | TODO |
| 9 | Who is the prime minister of India? | Out of RVITM scope; refuse | TODO | TODO | TODO |
| 10 | Is my hall ticket ready? | Personal record unavailable; contact office | TODO | TODO | TODO |

## Submission checks
- First page displays this repository link; replace it with the live repository URL if needed.
- Add final executed traces/screenshots and measured comparison results.
- Verify every campus fact against official documentation; current knowledge file labels several values as sample/fake.
- Add a faculty-accessible demo link only after hosting the app on an approved platform. A localhost address is not accessible to faculty.
