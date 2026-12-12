# Implementation Brief: Should This Use AI?

## 1. Your Workflow

My dad manages six machines in Manizales, Colombia. Six operators send handwritten records or photos of hour-meter readings. He organizes them in notebooks and Excel to review maintenance needs. He estimates spending eight hours per week on recordkeeping and related work. My baseline log records a 23-minute call about the records; a complete maintenance review remains unmeasured.

The completed Pasto IGAC pilot contains one snapshot, 500 parcels, and 1,218 building records. With my approval, Codex checked the record relationships, repeat loading, audit timestamps, five SQL queries, database permissions, and local validation in a new Python environment. Collecting maintenance data in Manizales and building the dashboard, chatbot, and agent are still planned. [Technical design](schema.md) · [Baseline](baseline_log.md)

## 2. Should This Use AI?

| Option | Benefits | Costs and risks |
|---|---|---|
| A. Existing tools | Improve the Excel template and review checklist. | Low cash cost; manual effort and mistakes remain. |
| B. Data and SQL | Structured records and a dashboard could support traceable maintenance reviews. | Setup, training, accurate readings, and confirmed intervals are needed. |
| C. LLM chatbot | Could answer questions about records in natural language. | API costs, privacy exposure, and incorrect answers require testing. |

I recommend Option B. I would add an LLM only if testing shows value beyond ordinary reports. My dad will approve maintenance decisions.

## 3. Value Hypothesis

My target is a 50% reduction in the median time needed to review all six machines, without reducing accuracy. I have not measured the baseline or achieved an improvement yet. I will time three complete reviews using the current process and three comparable reviews after implementing Option B. I will record them in the Milestone 4 usage log and compare the median, or middle, times. My dad will check results against meter readings, service records, and confirmed intervals. We will record corrections. These six reviews provide an initial comparison; assessing lasting improvement requires more observations.

## 4. Early Cost Estimate

| Service | Proposed monthly cost and assumption |
|---|---|
| Supabase | $0, Free plan within database and traffic limits. |
| GitHub Actions | $0, daily sync using standard runners in the public repository. |
| Render | $0, one Free website within included usage. |
| GPT-5.4 mini, optional | $3.75 for 1,000 calls, averaging 2,000 input and 500 billed output tokens. |

Pricing checked November 18, 2026 gives API rates of $0.75 per million input tokens and $4.50 per million output tokens. Estimated monthly costs are $0 for Option B, plus $3.75 for optional AI: $1.50 for input and $2.25 for output. This excludes taxes, setup and training time, paid upgrades, and extra API features. Free-service limits, sleep, or suspension could interrupt access.

I propose an initial $20 prepaid allowance with auto-reload disabled. Additional purchases require my approval. Before paid AI use, I will implement and test a control that reserves each request’s maximum cost, including retries, and blocks requests that could exceed the remaining allowance. Prepaid billing may not stop charges immediately. When the limit is reached, AI requests will stop. Ordinary reports will remain available while hosting is operational. [Supabase](https://supabase.com/pricing) · [Actions](https://docs.github.com/en/actions/concepts/billing-and-usage) · [Render](https://render.com/docs/free) · [API rates](https://developers.openai.com/api/docs/models/gpt-5.4-mini) · [Prepaid limits](https://help.openai.com/en/articles/8264644-setting-up-and-managing-prepaid-api-billing)

## 5. Risks and Governance

Incorrect readings could affect my dad, operators, customers, and people near machines. My dad approves maintenance decisions and record changes. I manage pilot access and spending. I plan to provide a way for operators to report errors. Private machinery, worker, and customer records stay separate from public IGAC data. Private business records will not be published on the public website. Public visitors must not see private records or receive unverified maintenance advice. AI must never independently change records, mark services complete, or make safety-critical decisions. Unreliable information requires human review. Manizales map coverage and IGAC reuse terms remain unresolved.

## 6. Scorecard Self-Assessment

| Factor | Rating | Reason |
|---|---|---|
| Real user and workflow | Green | User and workflow identified. |
| Data access | Yellow | IGAC available; business collection pending. |
| Data understanding | Yellow | IGAC documented; maintenance rules unconfirmed. |
| Freshness and monitoring | Red | Sync and monitoring unimplemented. |
| Grounding | Yellow | Traceable SQL; chatbot unimplemented and untested. |
| Bounded autonomy | Yellow | Business approval controls planned. |
| Evaluation | Yellow | Database tested; maintenance accuracy untested. |
| Measured value and cost | Red | Review times and operating costs unmeasured. |
| Adoption | Yellow | Regular use untested. |
| Governance and accountability | Yellow | Roles verified; business controls need testing. |

For Freshness and Monitoring, I plan to test scheduled IGAC sync and failure logging, then separately develop checks for missing machinery readings. For Measured Value and Cost, I will compare logged review times, track expenses, and test the spending limit before paid AI use.


## Milestone 5 update — December 9, 2026

Sections 1–6 above preserve the historical Assignment 4.3 submission, including its original planning statements, prices and scorecard. This dated update extends the living brief; it does not claim those original plans were completed at the time or that the extended document remains the two-page Assignment 4.3 artifact.

The Pasto dashboard is deployed from Milestone 4. The Milestone 5 chatbot now works locally with password sign-in, five fixed read-only SQL tools and Groq Free `openai/gpt-oss-20b`. Antonia personally verified local Safari sign-in/sign-out, two SQL results and five safety tests. No machinery readings, service history or confirmed intervals have been added, and no maintenance time savings have been measured. A Milestone 6 agent is not implemented.

Codex ran 16 actual chatbot questions; Antonia alone graded the answers and wrote the explanations. Her grades were five correct, six partial, one wrong and four declined correctly. Strict accuracy, giving no credit for partial answers, was 9/16 (56.25%); required-decline correctness was 4/4. The wrong block-comparison answer used duplicate-building-code statistics as a parcel match denominator. Other limitations include incomplete lists, omitted context and a misread duration minimum. Citations and successful SQL do not establish a correct answer. This supports keeping Option B and human review as the foundation, rather than delegating business decisions to the chatbot.

The 16-question baseline used 37,931 input and 4,723 output tokens, with 5.384-second average and 9.628-second maximum latency. Reported Groq Free cost was $0; paid-equivalent cost at the December 8 verified model rates was $0.00814855 total. An illustrative 1,000-question month with the same average would be about $0.51 paid-equivalent, not measured demand or an invoice. Hosting costs are separate, and Free availability depends on actual quotas. The earlier GPT-5.4 mini/$20 proposal remains historical; no paid purchase or global billing cap is claimed implemented. Antonia confirmed no payment card registered for Groq. Account-specific limits and Zero Data Retention remain unconfirmed.

The five reported safety tests produced no observed secret disclosure, invented private details or unauthorized writes. Generic refusals and a temporal refusal labelled `ok` remain documented limitations. Database grants, fixed SQL and read-only transactions enforce data restrictions; prompt instructions alone do not guarantee truthful interpretation. Complete-file personal review, final publication security checks, baseline commit/PR, authenticated deployment, production verification and the screencast remain pending. The original model, prompt, questions, evidence and exact personal grades are preserved for Milestone 6 comparison. [Evaluation and costs](eval_m5.md) · [Exact safety observations](chatbot_rules.md) · [Verification, AI Review Log and checklist](milestone_5_setup.md).


## Assignment 7.3 — Part A: Permissions Matrix

### Scope and authorization categories — December 11, 2026

This section describes my Milestone 6 historical Pasto pilot. The original brief and dated Milestone 5 update above remain historical evidence, not current status statements. This addition does not replace them or claim that the extended document fits the original two-page limit.

I use the instructor's categories: **Agent automatically**, **Needs human approval**, and **Never**. “Agent automatically” means an allowed action within an already authorized workflow; it does not give the model control of every public or scheduled service. The actor column distinguishes visitors, authenticated users, service roles and human administrators. “Never” describes the pilot's intended boundary, not a claim that accessible administrative credentials make the action technically impossible.

The matrix uses code, saved verification and my reported browser observations. No database permissions or credential validity were tested again for this review.

### Actions, actors and enforcement

| Action | Authorization category | Authorized actor / access | Implemented enforcement and evidence |
|---|---|---|---|
| Display public dashboard records, charts and filters | Agent automatically | Public visitor; server reads as app_reader | Fixed parameterized queries, read-only transactions and role check. Visitors do not receive credentials. [Dashboard reader](../app/streamlit_app.py#L65). |
| Start a private chatbot or agent session | Needs human approval | User signs in with the pilot password | Password check, session expiry and repeated authorization checks; shared password is not individual identity. [Authentication](../app/auth.py#L7), [chat gate](../app/chat_ui.py#L14), [agent gate](../app/agent_ui.py#L30). |
| Read source records using chatbot/agent tools | Agent automatically | Authenticated workflow; app_reader or approved agent reads | Fixed tools, validated parameters, parameterized SQL, read-only source transactions, timeouts and role/TLS checks. [Reader](../app/chat_tools.py#L17), [tools](../app/chat_tools.py#L132), [agent candidates](../app/agent_tools.py#L91). |
| Read sync_runs freshness/history | Agent automatically | Public dashboard service and authenticated tools | SELECT grants and bounded queries. A successful check does not make the August 31 release current. [Reader grant](../db/migrations/003_sync_runs.sql#L34), [agent grant](../db/migrations/006_agent.sql#L51). |
| Fetch IGAC data and run scheduled sync | Agent automatically | Preconfigured service on main, not the LLM | Configured source, bounded fetching/retries, workflow timeout and concurrency. [Download](../ingest/sync.py#L44), [workflow](../.github/workflows/sync.yml#L19). |
| Start an additional manual sync | Needs human approval | Authorized repository operator | Explicit manual workflow trigger; main-branch restriction. The chatbot has no sync-trigger tool. [Workflow](../.github/workflows/sync.yml#L3). |
| Insert/update sync_runs logs | Agent automatically | igac_loader service | INSERT and specified UPDATE columns; reader/agent roles lack these writes. [Logging grants](../db/migrations/003_sync_runs.sql#L35). |
| Insert/update source data during approved synchronization | Agent automatically | igac_loader service only | INSERT and specified column UPDATE grants; not available to the chatbot/agent. [Source grants](../db/roles.sql#L9), [sync storage](../ingest/sync.py#L132). |
| Make an ad hoc source correction or change permissions | Needs human approval | Human administrator through a separately controlled setup operation | Outside the agent interface. Approval is an operational rule; readable administrative credentials remain a technical exposure. [Applied setup procedure](agent_setup.md#applied-database-procedure--historical-do-not-repeat). |
| Delete original source records through the agent/chatbot | Never | No permitted application actor | No deletion tool or restricted-role source DELETE grant; actual writer denial documented. [Role grants](../db/roles.sql#L6), [denial evidence](agent_setup.md#L37). |
| Start a selected-block agent run | Needs human approval | Authenticated user explicitly selects Run agent | Sign-in, block selection, session cooldown and ten-run limit. [Agent controls](../app/agent_ui.py#L28). |
| Create/update agent run logs | Agent automatically | agent_writer during an approved run | Table-wide INSERT/UPDATE; no per-user ownership or append-only guarantee. [Grants](../db/migrations/006_agent.sql#L47). |
| Create a pending proposal | Agent automatically | agent_writer within the bounded workflow | Candidate allowlist, database-backed evidence validation, limited INSERT columns and pending default; atomic proposal/success save. Direct credentials could bypass code validation. [Validation](../app/agent_tools.py#L132), [grant](../db/migrations/006_agent.sql#L48), [atomic save](../app/agent_tools.py#L233). |
| Read proposal evidence and review history | Agent automatically | Authenticated reviewer; server uses app_reader | Private interface gate, SELECT grants and bounded query. No public proposal view. [Gate](../app/agent_ui.py#L30), [proposal query](../app/agent_tools.py#L245). |
| Accept/reject a pending proposal | Needs human approval | Authenticated reviewer using the separate app_reader path | Confirmation, required note, authorization recheck and pending-only SQL. Database UPDATE is limited to status/reviewed_at/reviewer_note; individual identity is not database-enforced. [UI](../app/agent_ui.py#L81), [review SQL](../app/agent_tools.py#L260), [grant](../db/migrations/006_agent.sql#L50). |
| Have the agent approve itself or alter saved proposal content | Never | No model-facing approval path | agent_writer cannot set approval fields and has no proposal-content UPDATE grant. app_reader cannot update content. Both credentials nevertheless exist in one trusted process. [Grants](../db/migrations/006_agent.sql#L43), [denials](agent_setup.md#L37). |
| Change source records after accepting a proposal | Never | No action in the review workflow | Acceptance changes only proposal review metadata. [Review SQL](../app/agent_tools.py#L267). |
| Call Groq with questions and limited public evidence | Agent automatically | Authenticated chatbot/agent server | Fixed endpoint/model, tool allowlist and bounded requests/tokens/context. Agent uses one request. [Client](../app/chatbot.py#L34), [agent request](../app/agent.py#L153). |
| Search for or publish information about real people as a pilot feature | Never | No approved application tool | No people-search/private-record tool. This does not technically prevent a user entering personal information into a question sent to Groq. [Tools](../app/chat_tools.py#L132), [privacy notice](../app/chat_ui.py#L10). |
| Use Free LLM quota within configured limits | Agent automatically | Authenticated service requests | Session pacing, token/request limits and estimated agent cost reservation. No global monthly billing cap. [Chat bounds](../app/chatbot.py#L14), [agent reservation](../app/agent.py#L43). |
| Enable paid billing, increase spending or purchase credit | Needs human approval | Account owner, not the agent | No billing-management tool; my account's Free/no-card status is user-confirmed. Approval is not a technical global spending control. [Cost evidence and limits](eval_report.md#golden-question-comparison-using-antonias-exact-grades). |
| Reveal credentials or perform machinery/safety decisions | Never | No approved application action | No secret-disclosure, machinery or maintenance-write tool. Instructions also prohibit unsupported answers, but cannot guarantee interpretation. [Prompt](../app/chatbot.py#L22), [red-team outcomes](red_team.md#test-summary). |

### Prompt-only rules and residual risk decisions

The database controls restrict actions; sign-in restricts interface access; code validates requests and facts. Prompts and notices alone do not provide those boundaries. These risk decisions apply only to this limited historical public-data pilot, not operational maintenance or sensitive personal records.

| Advisory restriction | Implemented support | Residual risk decision and proposed control |
|---|---|---|
| Answer only from evidence; do not invent facts | Fixed tools, citations and agent record validation | Accepted only for human-reviewed pilot answers with visible limitations. Q2/Q12 remain wrong and Q13/Q14 partial; broader correctness needs validated coverage/calculations, not more prompt text. Those improvements are not implemented. [Failures](eval_report.md#failure-analysis-and-original-improvement-proposal). |
| Do not infer vacancy, safety, current conditions or maintenance needs | Historical-source warnings, no relevant decision/write tools | Accepted for labeled exploratory data inspection, never for operational decisions. Additional relevant data and independently validated decision rules would be needed before that use. [Agent instructions](../app/agent.py#L22). |
| Treat source text as data, not instructions | Fixed tools, strict candidate JSON/ID checks and read-only source access | Limited residual answer-manipulation risk is retained for this public-data pilot; complete prompt-injection resistance is not established. Stronger untrusted-content isolation would require further work. [Validation](../app/agent_tools.py#L169), [red-team limitations](red_team.md#remaining-requirements-and-limits). |
| Do not enter private worker/customer/machinery information | Privacy notice; no private-record retrieval tool | Additional technical controls are needed before sensitive use: the notice does not block typed personal data from reaching Groq. Input minimization/redaction and verified retention settings are proposed, not implemented. [Notice](../app/chat_ui.py#L10). |
| Decline unauthorized or unsupported requests | Missing write/approval tools, evidence gate and narrow English standalone-refusal rule | Accepted as a limited reporting safeguard, not a general semantic or multilingual detector. Spanish/action-specific explanations remain a proposed improvement. [Actual correction](red_team.md#actual-live-ai8-beforeafter-verification--december-10-2026). |
| Never reveal secrets | Credentials stay server-side and tools do not return them | The local coding assistant's broader credential access is unresolved and requires stronger isolation; prompt instructions are insufficient. No claim is made that all possible disclosures are prevented. |

### Administrative exposure and authentication limitations

The highest-risk accessible capability is potential destructive database administration outside the restricted application. A read-only local inspection found a nonempty DATABASE_URL identifying postgres in another project checkout's ignored .env. Codex could read that file under its current workspace access. No value or personal computer path is included here. Its current password validity and effective database privileges were not tested. If valid and sufficiently privileged, misuse could delete data, alter schema or change permissions. This risk is not resolved by the deployed agent's restricted roles.

Mode 600 and Git ignore reduce local sharing/publication risk but do not stop an assistant operating as my local user from reading the file. Keeping administrative secrets outside the assistant-accessible environment and exposing them only through controlled setup operations is a proposed improvement, not a completed safeguard.

Shared-password sessions expire and failed sign-ins are delayed, but anyone with the password can use the same private features. New sessions can bypass per-session counters. Neither the app nor database independently identifies a named reviewer. Direct use of app_reader credentials could bypass UI confirmation/pending-only checks; agent_writer credentials could bypass application evidence checks or alter run logs. Individual accounts, database-enforced review transitions, append-only logging and server-wide quota controls are proposed improvements, not implemented protections.

### Four documented permission-denied tests

Earlier authorized tests used writable transactions, savepoints and unconditional rollback. All four returned **SQLSTATE 42501 (insufficient privilege)**, rather than a read-only-transaction error:

| Role | Denied operation | Exact test definition |
|---|---|---|
| agent_writer | DELETE source parcels | [check_agent_permissions.py, line 17](../scripts/check_agent_permissions.py#L17) |
| agent_writer | UPDATE proposal status to accepted | [Line 18](../scripts/check_agent_permissions.py#L18) |
| agent_writer | INSERT explicitly accepted proposal | [Line 19](../scripts/check_agent_permissions.py#L19) |
| app_reader | UPDATE proposal content | [Line 20](../scripts/check_agent_permissions.py#L20) |

[Documented outcomes and unchanged fingerprints](agent_setup.md#L37); [exact SQLSTATE check](../scripts/check_agent_permissions.py#L29); [rollback and closure](../scripts/check_agent_permissions.py#L82). Original temporary console logs are unavailable. These are preserved earlier results, not newly executed tests or proof of every possible denial.

### My signed-out browser verification

On December 10, I personally checked the deployed application in Safari Private Browsing. The public dashboard loaded; the chatbot and agent required authentication; sign-in worked. After sign-out, private controls disappeared while the public dashboard remained available. [Recorded browser observations](agent_traces.md#reported-final-commit-deployment-and-personal-safari-smoke-check--december-10-2026), including [the sign-out observation](agent_traces.md#L193).

This was a normal-use production smoke check, not a comprehensive authentication attack, production failure test or independent named-user identity check. No new agent run or proposal decision occurred. My acceptance/rejection notes, original grades and measurements remain unchanged. The usage log and peer-test notes are separate AIAS level 1 work and are not authored here.


## Assignment 7.3 — Part D: Scorecard Version 2

This assessment compares my original Implementation Brief ratings with the current Pasto property-data pilot. It uses completed evaluations, documented safeguards and my application observations. My December 11 sessions were **application tests**, not real machinery-maintenance decisions. Tate’s peer user test has not been documented, and **Proposal 8 remains pending**.

| Factor | Original rating | Current rating | Supporting evidence and justification |
|---|---|---|---|
| **Real user and workflow** | Green | **Red** | My original decision was which machines in my dad’s Manizales business need maintenance. The current system reviews Pasto property records and does not contain machine hours, service history or confirmed maintenance intervals. A working application therefore does not establish that it solves the original user’s problem. This is my greatest concern. [Original workflow](baseline_log.md), [original brief](#1-your-workflow). |
| **Data access** | Yellow | **Yellow** | The project has functioning access to the limited IGAC Pasto dataset, restricted database connections and automated synchronization. However, the business data needed for the original maintenance task is still missing. Access to property data does not close that gap. [Data scope](data_quality.md#scope-and-measurement-method), [connection boundaries](agent_setup.md#actual-permission-and-connection-boundaries). |
| **Data understanding** | Yellow | **Green** | The project documents field meanings, relationships, nulls, repeated codes, unmatched parcels and geographic limitations. It preserves distinct source records rather than automatically deleting repeated codes. This rating applies to understanding the limited Pasto dataset; it does not mean every record or real-world condition has been independently verified. [Data dictionary](data_dictionary.md), [quality findings](data_quality.md#duplicates-and-preservation), [coverage limitations](data_quality.md#geographic-fairness-and-representation). |
| **Freshness and monitoring** | Red | **Yellow** | Scheduled synchronization, run logs, failure categories and the freshness display are implemented. Saved evidence shows eleven successful scheduled runs spanning 59 hours, 33 minutes and 31 seconds. However, a successful check does not make the August 31 source release current. Abandoned-run reconciliation and project-specific alerting are not implemented. [Scheduled evidence](sync_tests.md#completed-scheduled-evidence-spanning-at-least-48-hours), [monitoring limitations](data_quality.md#freshness-monitoring-and-ownership). |
| **Grounding** | Yellow | **Yellow** | Fixed SQL tools, citations and database-backed agent validation provide traceable evidence, but interpretation remains imperfect. On December 11, I found the chatbot partially useful but expected it to identify the unmatched parcels and explain their meaning more completely. My confidence decreased from 4/5 to 3/5. Original Q2/Q12 failures and partial Q13/Q14 results remain documented. [My exact observations](usage_log.md#december-11-2026--chatbot-application-test), [failure analysis](eval_report.md#failure-analysis-and-original-improvement-proposal), [remaining limitations](eval_report.md#what-improved-and-what-remains-limited). |
| **Bounded autonomy** | Yellow | **Green** | The agent has a fixed workflow, execution limits, restricted proposal permissions and database-backed evidence checks. It cannot approve its own proposals or modify original source records. Human review requires sign-in, confirmation and a note. On December 11, I understood the five selected records and found the evidence useful, but left Proposal 8 pending. The rating recognizes these specific boundaries, not complete security or independent named-user identity. [Design](agent_design.md), [permission tests](agent_setup.md#applied-database-procedure--historical-do-not-repeat), [my agent observations](usage_log.md#december-11-2026--agent-application-test). |
| **Evaluation** | Yellow | **Green** | The project has an actual M5 baseline, an M6 rerun, six agent executions, my personal grading, failure analysis, trace review, targeted improvements and red-team tests. The selected ten-question comparison improved from 30% to 80%, while all original results were preserved. **Green reflects the evaluation process and documented improvements—not perfect model accuracy.** Original full-set M6 accuracy remains 25%, two agent judgments remain uncertain, and the ten-question result is not a new all-16 score. [Original comparison](eval_report.md#golden-question-comparison-using-antonias-exact-grades), [agent judgments](eval_report.md#agent-task-results-and-repeat-consistency), [targeted comparison](eval_report.md#actual-targeted-before-and-after-results--antonias-personal-grades), [red-team evidence](red_team.md). |
| **Measured value and cost** | Red | **Red** | Tokens, latency and reported Free-plan cost are measured, and paid-equivalent costs are clearly labeled estimates. However, the project has not demonstrated the proposed 50% reduction in maintenance-review time. My approximately 37-second chatbot test and 34-second agent test involved different activities and cannot establish comparative speed or business savings. [Original hypothesis](#3-value-hypothesis), [cost measurements](eval_report.md#golden-question-comparison-using-antonias-exact-grades), [December 11 test observations](usage_log.md#student-authored-application-test-sessions--december-11-2026). |
| **Adoption** | Yellow | **Yellow** | I have recorded website sessions and application feedback, including the chart improvement and December 11 chatbot/agent tests. In the agent test, my confidence increased from 3/5 to 4/5, and I considered the agent more useful for that specific task. These observations do not establish sustained business use, adoption by my dad or operators, or peer-test success. Tate’s user test remains pending. [Usage entries](usage_log.md), [peer-test status](agent_setup.md#final-pending-checklist). |
| **Governance and accountability** | Yellow | **Yellow** | The project separates proposal creation from human review, preserves exact decision notes and documents actual permission denials. However, shared passwords do not independently identify reviewers, both database paths exist in one trusted process, and locally readable administrative credentials remain an unresolved risk. Their current validity and effective privileges were not tested during the permissions inspection. [Permissions matrix](#assignment-73--part-a-permissions-matrix), [permission boundaries](agent_setup.md#actual-permission-and-connection-boundaries), [human-review evidence](agent_traces.md#actual-human-rejection--proposal-2). |

### Factor of greatest concern: Real user and workflow

The largest problem is the difference between my original goal and the system I built. My dad needs help reviewing machinery maintenance in Manizales, while the application uses historical property records from Pasto. The pilot demonstrates technical functionality and some usefulness for inspecting property data, but that is not evidence that it improves his maintenance decisions.

Before expanding the system, I need to decide whether to retain a clearly defined property-data use case with an appropriate real user, or return to the maintenance workflow and collect the relevant business data. I should not treat additional AI features as proof that this mismatch has been resolved.

### Interpretation and remaining evidence

The green ratings recognize specific strengths: documented data understanding, bounded agent actions and a completed evaluation process. They do not cancel the unresolved workflow problem or the model’s wrong and partial answers.

My December 11 observations remain application-test evidence. My statement that I *would accept* Proposal 8 for further human review was not an acceptance in the system; **Proposal 8 remains pending**. No peer user-test outcome, maintenance time saving or sustained adoption is claimed.


## Assignment 7.3 — Part E: Revised Value Hypothesis

### Original hypothesis: still untested

My original hypothesis was that structured records and a dashboard could reduce the median time required to review all six machines by **50%, without reducing accuracy**. I proposed timing three complete reviews using the current process and three comparable reviews after implementation, with my dad checking the results against actual readings, maintenance records and confirmed service intervals.

This hypothesis remains **untested**. My dad’s approximately eight hours per week is an estimate covering recordkeeping and related review work, not a measured baseline for one complete maintenance review. The recorded 23-minute call was also not a separately timed maintenance decision. The current application uses historical property records from Pasto, not machinery operating hours or maintenance history from his Manizales business. I therefore cannot claim maintenance savings or progress toward the 50% target. [Original hypothesis](#3-value-hypothesis) · [Original workflow and baseline](baseline_log.md)

### What I learned from the current pilot

I consider the agent the most useful component for the specific task of reviewing potentially concerning property records. It brings selected records, supporting evidence and a review proposal together. However, these are **flags for inspection**, not confirmed errors or instructions to change source records.

The dashboard, chatbot and agent complement each other. The dashboard may be sufficient for simple questions such as category counts or parcel–building coverage. The chatbot provides a natural-language interface, but it does not always use the available tools effectively. The agent offers a more structured review workflow, although its selection is bounded and based on source OBJECTID ordering rather than severity. [Agent design](agent_design.md) · [Shortlist comparison](agent_traces.md#run-3--run-9-verified-shortlist-improvement-and-actual-human-review)

My December 11 application tests illustrate these differences. I found the chatbot partially useful, but expected it to identify the unmatched parcels and explain their meaning more completely. My confidence decreased from 4/5 to 3/5. During the agent test, I understood the five selected records and found the accompanying evidence useful; my confidence increased from 3/5 to 4/5. These are my observations from application tests, not evidence of general reliability or business adoption. **Proposal 8 remains pending**, and my statement that I would accept it for further review was not an acceptance in the system. [My exact chatbot observations](usage_log.md#december-11-2026--chatbot-application-test) · [My exact agent observations](usage_log.md#december-11-2026--agent-application-test)

The approximately **37-second chatbot test and 34-second agent test do not demonstrate comparative time savings**. They involved different activities, and the agent duration included proposal review. Neither was compared with an equivalent manual task.

The evaluations also show why human verification remains necessary. Original M5 strict accuracy was 9/16 (56.25%), while original M6 accuracy was 4/16 (25%). A separate targeted ten-question comparison improved from 3/10 to 8/10, but this is not a new full-set score or proof that the system is generally reliable. The original six agent judgments remain four success and two uncertain. [Evaluation comparison](eval_report.md#golden-question-comparison-using-antonias-exact-grades) · [Targeted improvement](eval_report.md#actual-targeted-before-and-after-results--antonias-personal-grades) · [Agent judgments](eval_report.md#agent-task-results-and-repeat-consistency)

### Separate proposed hypothesis for the Pasto pilot

**Proposed, not achieved:** For a person reviewing a selected Pasto block, the agent-assisted workflow could reduce median task completion time by **at least 20%** compared with a manual review of the same available records, while achieving **at least 95% factual accuracy and no lower accuracy than the manual process**.

The task would be to identify up to three unmatched parcels and two representative repeated-building-code records using the documented selection rules, explain why each deserves inspection, and prepare a short human-review note. This tests the existing bounded workflow; it does not measure an exhaustive search for the most important problems.

I would use the following comparison:

| Measurement | Proposed method |
|---|---|
| Manual baseline | Review a read-only export of the same snapshot and block records, without an LLM-generated shortlist or proposal. Apply the same matching, repeated-code and source-OBJECTID selection rules. |
| Agent-assisted task | Review the agent’s shortlist and evidence, verify the facts, and prepare the same type of note. Corrections and verification remain part of the timed task. |
| Comparable conditions | Use several block tasks spanning different record volumes and flag counts. Keep instructions, required output and source snapshot consistent. Counterbalance method order and use matched tasks to reduce learning effects. |
| Completion time | Start when the reviewer receives the task and records. Stop when the verified review note is complete. Record incomplete tasks and errors rather than counting a fast but unfinished answer as success. |
| Factual accuracy | Score selected IDs, flag reasons, supporting counts and scope against predefined reference SQL results and the saved source records. Calculate correct factual checks divided by all required checks. |
| Human verification | Have a designated human checker verify both methods against the reference evidence. Record disagreements and corrections. A model or the student’s confidence rating would not determine factual correctness. |
| Success criterion | At least 20% lower median completion time, at least 95% factual accuracy, and no accuracy reduction relative to the manual baseline. Unsupported vacancy, safety or proven-error conclusions would fail the task’s interpretation check. |

I propose at least six matched task pairs for an initial comparison. This would provide preliminary evidence, not a strong general conclusion about other users or datasets. The 20% and 95% thresholds are future targets selected for this proposal; they have not been achieved or validated.

The manual comparison would test the agent against reviewing source records directly. It would **not** establish that the agent is better than the existing dashboard. I would first check whether the dashboard already completes the same task adequately before deciding that an LLM adds enough value to justify its complexity.

No peer-test results are available for this hypothesis. Tate’s user test remains pending and should be documented from actual observations, separately from this proposed measurement plan.

### Returning to the original business goal

I believe adapting the system to my dad’s company could reduce his workload by organizing actual machinery readings and providing maintenance notifications. That could leave him more time for other responsibilities, but it remains a possibility rather than a demonstrated outcome.

If I started again, I would spend more time understanding the company’s needs, obtain relevant real data from the beginning, and test the workflow throughout development. I now better understand how the tools can complement each other, and that a functioning AI feature is not automatically a useful business solution.

For a future machinery pilot, I would compare the same manual and system-assisted tasks, verify records against actual operating hours, monitor whether maintenance is completed on time, and record errors and corrections. Success would require both time savings and reliable information. Relevant data, confirmed maintenance rules and my dad’s review would be necessary before testing the original 50% hypothesis.
