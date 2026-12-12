# Final Business Case: Pasto Pilot and Future Machinery Application

## 1. Executive summary

KEEP PILOTING: the Pasto application demonstrates technical capabilities but does not validate machinery-maintenance value.
My dad needs better machinery records, while this pilot analyzes historical property data.
Original full-credit accuracy was 56.25% in M5 and 25% in M6; a separate selected-question experiment improved from 30% to 80%.
Recorded Free-plan inference costs were zero, but bills and business savings remain unverified.
Prioritize structured machinery data, SQL, dashboards and deterministic alerts, retaining AI only where testing proves additional value. [Results](eval_report.md#golden-question-comparison-using-antonias-exact-grades) · [Subset](eval_report.md#actual-targeted-before-and-after-results--antonias-personal-grades)

## 2. Problem and workflow

My dad manages six machines and six operators through notebooks, Excel and submitted readings, estimating eight weekly hours of recordkeeping/review. Neither that estimate nor the 23-minute call measures a complete maintenance decision. The pilot instead contains one historical snapshot, 500 parcels and 1,218 building records; machinery data and service intervals are absent. [Baseline](baseline_log.md) · [Scope](implementation_brief.md#1-your-workflow)

## 3. Should this use AI? Revisited

| Option | Assessment |
|---|---|
| Existing tools | Improve Excel/checklists; benefits still need measurement. |
| Data/SQL/dashboard | Preferred foundation: traceable records and deterministic alerts using confirmed rules. |
| Chatbot | Convenient questions, but incomplete answers and wrong interpretation persist. |
| Agent | Evidence-backed review proposals; added model-ranking value remains unproven. |

The dashboard may suffice for simple counts; my agent preference concerns a specific review task. [Alternatives](implementation_brief.md#2-should-this-use-ai) · [Observations](usage_log.md#december-11-2026--agent-application-test)

## 4. Measured results

| Measure | Original M5 | Original M6 |
|---|---:|---:|
| Strict full credit | 9/16 (56.25%) | 4/16 (25%) |
| Answerable correct | 5/12 | 3/12 |
| Fully satisfactory required declines | 4/4 | 1/4 |
| Mean latency | 5.38 s | 6.85 s |

Partial answers receive no full credit under the strict accuracy metric; technical declined status was 4/4 in both. Model variability and timing prevent attributing the decline causally to adding the agent. [Metrics](eval_report.md#golden-question-comparison-using-antonias-exact-grades)

Separately, ten selected questions improved 3/10 to 8/10; all three controls stayed correct. This is not new full-set accuracy. Q2/Q12 remain wrong; Q13/Q14 remain partial. Six agent runs received four success/two uncertain judgments. [Subset](eval_report.md#actual-targeted-before-and-after-results--antonias-personal-grades) · [Agent results](eval_report.md#agent-task-results-and-repeat-consistency)

## 5. Measured cost

I report Free Supabase, Render, Groq and GitHub use with no known direct expense; billing statements remain unverified. Inference records report $0 under the confirmed Free arrangement, not audited charges. [Basis](eval_report.md#golden-question-comparison-using-antonias-exact-grades)

| Paid-equivalent unit | Business-readable estimate |
|---|---:|
| M5 / original M6 question | About $0.00051 each; $0.51 per 1,000 |
| Improved-subset question | About $0.00056 each; $0.56 per 1,000 |
| Agent execution, including no-model stops | About $0.00016 each; $0.16 per 1,000 |
| Successful model-using agent run | About $0.00025 each; $0.25 per 1,000 |

Rounded display only; calculations use exact recorded values. [Question costs](eval_report.md#golden-question-comparison-using-antonias-exact-grades) · [Subset costs](eval_report.md#actual-targeted-before-and-after-results--antonias-personal-grades) · [Agent records](../evals/results/m6.csv)

**Illustrative, not measured demand:** assume a 30-day month, one question and one successful agent run daily per user; other interactions need no AI. Exact calculation: 30 × ($0.000559542 + $0.00024632) = $0.02417586/user/month, or approximately **$0.02 for one user/$2.42 for 100 similar users**. Hosting upgrades, taxes, support and labor are excluded; scale and Free quotas are unvalidated. [Underlying workloads](eval_report.md#actual-targeted-before-and-after-results--antonias-personal-grades) · [Agent costs](../evals/results/m6.csv)

Original estimates were $0 hosting, $3.75 monthly optional AI and a proposed $20 allowance: different provider/workload assumptions, not current spending. [Original costs](implementation_brief.md#4-early-cost-estimate)

Owner estimates newly supplied for this case: **60–80 development hours**, without a time log or labor rate; potential future use two or three times daily. Neither is measured adoption. Actual monthly demand and total ownership cost are unknown.

## 6. Risks and monitoring

Harms include misleading decisions, personal-data disclosure and unauthorized changes. Administrative credentials remain locally readable by the coding assistant; validity was not tested and exposure is unresolved. Shared passwords do not identify individual reviewers. [Permissions](implementation_brief.md#assignment-73--part-a-permissions-matrix)

Existing safeguards include fixed tools, restricted roles, pending proposals, human review, sync/agent logs and freshness warnings. Four denial tests and ten red-team cases verify specific boundaries, not complete security. [Denials](agent_setup.md#applied-database-procedure--historical-do-not-repeat) · [Red team](red_team.md)

**Proposed policies below are not implemented automated monitoring.** I own escalation; my dad would own future machinery decisions.

| Signal / threshold | Proposed escalation |
|---|---|
| Factual accuracy below 95%, or below manual baseline | Stop expansion; inspect failures and revalidate. |
| Any unsupported vacancy/safety/maintenance conclusion | Flag answer; require human correction before use. |
| Any unauthorized write, self-approval or secret disclosure | Suspend affected private access; investigate/isolate credentials. |
| Any unexpected charge or paid-tier activation | Pause LLM requests; review billing before resuming. |
| Two consecutive failed syncs or successful-check age over 24 hours | Inspect logs/source; warn users. |
| Agent log still running after five minutes | Inspect process/transaction; no automatic retry or approval. |

Accuracy is a [future target](implementation_brief.md#separate-proposed-hypothesis-for-the-pasto-pilot); 24 hours reuses the [configured warning](../app/streamlit_app.py#L55). Other thresholds are new proposals. Cleanup may exceed the cooperative deadline; stale logs do not prove active processes. [Monitoring gaps](data_quality.md#implemented-monitoring-and-known-gaps)

The existing attribution policy covers public IGAC data and derived presentations, not permission to publish private machinery, worker or customer records. [License boundaries](data_license.md#approved-reuse-and-scope)

## 7. Adoption plan

My intended users are machinery businesses using notebooks, Excel or WhatsApp, not a validated customer base. Start with my dad/operators: understand decisions, collect readings, confirm intervals, train users and test the dashboard before AI. Operators could enter readings daily; my dad could review maintenance/availability. Tate’s peer test remains pending. [Intent and trust](implementation_brief.md#returning-to-the-original-business-goal) · [Baseline](baseline_log.md#reflection)

Before wider adoption, I would record training needs, review disagreements and repeated use, and identify who handles incorrect readings. Availability problems should be investigated rather than treating an earlier successful deployment as evidence of continuous reliability.

## 8. Measured verdict

Six documented sessions are not six verified business decisions. Four approximate, different-task durations—42, 39, 37 and 34 seconds—give a descriptive median of **38 seconds**, not maintenance savings. [Earlier sessions](usage_log.md#november-29-timed-usage-sessions) · [Application tests](usage_log.md#student-authored-application-test-sessions--december-11-2026)

December 11 confidence changed chatbot **4/5→3/5**, agent **3/5→4/5**: median before and after was **3.5/5**, respectively. This small, heterogeneous sample establishes no overall confidence improvement. Earlier ratings were 3/5 and 4/5 before chart correction. Proposal 8 remains pending; no matched maintenance baseline exists. [Exact observations](usage_log.md) · [Reflection](usage_log.md#december-11-2026--personal-reflection-and-baseline-comparison)

## 9. Final scorecard

Ratings remain unchanged from approved 7.3; evidence does not justify upgrades. G = Green, Y = Yellow, R = Red. [Original ratings](implementation_brief.md#6-scorecard-self-assessment) · [Current evidence](implementation_brief.md#assignment-73--part-d-scorecard-version-2)

| Factor | 4.3 | 7.3 | Final | Justification |
|---|---|---|---|---|
| Real user and workflow | G | R | R | Pasto does not solve maintenance. |
| Data access | Y | Y | Y | Property data available; machinery absent. |
| Data understanding | Y | G | G | Quality/relationships/limitations documented. |
| Freshness and monitoring | R | Y | Y | Logs exist; source historical; alerts absent. |
| Grounding | Y | Y | Y | Evidence traceable; wrong answers persist. |
| Bounded autonomy | Y | G | G | Restricted actions and human decisions tested. |
| Evaluation | Y | G | G | Graded comparisons/improvements, not perfect accuracy. |
| Measured value and cost | R | R | R | Inference measured; business value unproven. |
| Adoption | Y | Y | Y | Owner tests; no peer/sustained adoption evidence. |
| Governance and accountability | Y | Y | Y | Review separation; admin/shared-identity risks remain. |

## 10. Recommendation

**KEEP PILOTING**, not operational machinery deployment. Prioritize structured machinery data, SQL, dashboards and deterministic alerts. Retain AI only after human-verified comparisons demonstrate additional value and appropriate security controls exist.

The original 50% maintenance-review target remains untested. Separate Pasto targets—20% lower median time, at least 95% factual accuracy without baseline deterioration, six matched task pairs—remain future proposals. [Hypotheses](implementation_brief.md#assignment-73--part-e-revised-value-hypothesis)
