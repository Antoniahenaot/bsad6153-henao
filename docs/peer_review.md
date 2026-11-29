# Milestone 4 Peer Code Review

## Partner and review scope

**Reviewer:** Antonia Henao Trujillo

**Partner:** Tate Cuffy

**PR:** [Milestone 4 PR #7](https://github.com/tatecuffy/bsad6153-cuffy/pull/7)

**Reviewed commit:** `293ea37987cbedb697848527f66e3a5bbc5dcb84`

**Published comments:** November 29, 2026

Codex performed an initial read-only review with Antonia's authorization. It inspected the application, SQL access code, configuration, tests, and documentation for credential exposure, parameterized queries, read-only access, numerical logic, freshness, error handling, and assignment evidence.

Antonia personally posted the three comments below. Codex subsequently verified their published text, author, timestamps, and direct URLs.

## Published findings

| Finding | Evidence and assessment | Published comment |
|---|---|---|
| Freshness configuration mismatch | `render.yaml`, lines 15–16, declares `FRESHNESS_HOURS`, but `app/dashboard_data.py`, line 12, hardcodes 24. Current values agree, but changing Render alone would not change behavior. Confirmed, minor configuration inconsistency. Antonia personally opened and visually inspected these lines. | [Comment 1](https://github.com/tatecuffy/bsad6153-cuffy/pull/7#issuecomment-7259071205) |
| Unnecessary environment variables | `render.yaml`, lines 19–22, includes `ANTHROPIC_API_KEY` and `APP_PASSWORD`, although the public dashboard requires neither. Confirmed configuration cleanup; variable names are not exposed credential values. | [Comment 2](https://github.com/tatecuffy/bsad6153-cuffy/pull/7#issuecomment-7259077414) |
| Country-selector usability | `app/streamlit_app.py`, lines 128–130, gives both selectors the same country list. Duplicate selections are possible, but validation blocks the query and comparison. Excluding the first country from the second selector would prevent an avoidable warning. This is a usability suggestion, not an incorrect-calculation or SQL-injection defect. | [Comment 3](https://github.com/tatecuffy/bsad6153-cuffy/pull/7#issuecomment-7259081154) |

The comments were published at **16:39:07, 16:39:36, and 16:39:54 UTC**, respectively—**11:39:07, 11:39:36, and 11:39:54 in Bogotá**, on November 29, 2026.

## AI assistance and personal verification

The initial Codex review identified the freshness mismatch and unnecessary environment variables. Antonia personally verified the freshness mismatch by visually inspecting `render.yaml`, lines 15–16, and `app/dashboard_data.py`, line 12.

The country-selector usability opportunity was **missed by the initial Codex review**. It was identified during an additional **ChatGPT-assisted screenshot review**, followed by a Codex inspection of the complete relevant validation, calculation, and test code. **Independent human discovery of this third finding has not yet been established.** It must not be presented as an independently discovered human finding.

That follow-up established:

- `valid_selection()` rejects repeated country codes.
- `observations_for()` displays a warning and returns before executing the annual query.
- `inflation_view()` returns before calling `summarize_inflation()`.
- The summary helper does not itself reject identical countries, but the current UI path protects it.
- Existing unit and UI tests cover duplicate selections and check that no additional annual query runs.

Antonia posted the third comment with that distinction intact: the existing safeguard works; the suggestion improves usability.

## Assessment of the initial AI findings

| Initial finding | Final assessment |
|---|---|
| Unnecessary Render AI/password variables | Valid configuration concern, not a credential leak; inherited configuration rather than a newly introduced application defect. |
| Hardcoded freshness threshold despite Render setting | Confirmed minor configuration inconsistency; personally checked by Antonia. |
| Specification still labeled an unapproved draft | Minor documentation inconsistency against the reported approval history; not a runtime defect. Not among the three published comments. |
| TLS enforcement not established by reviewed code | Unconfirmed security concern. The private URL or server configuration may already require TLS. No insecure connection was demonstrated. |
| Deployed reader permissions unverified | Documented verification gap, not proof that the reader can write. The app checks `app_reader` and uses read-only transactions; deployed credential evidence remains separate. |
| Pending deployment and submission deliverables | Accurately disclosed work-in-progress requirements, not application-code defects. |
| Nonzero baseline on line charts | Not automatically a defect. Unlike bar charts, time-series line charts may use a nonzero axis; visual interpretation still deserves care. |
| Same-country comparison | Not a confirmed calculation defect: existing validation and tests prevent it. The selector improvement was absent from the initial findings. |

## Positive observations

The inspected code uses fixed SQL with bound parameters, checks the reader role, applies query timeouts, distinguishes zero from missing values, calculates inflation averages over shared numeric years, and preserves gaps in unemployment changes. Friendly error messages avoid displaying raw database errors.

Credential-pattern checks found no matches in the eleven changed files. This was not a complete Git-history or comprehensive security audit.

## Review limitations

- Tate's application and tests were inspected, **not executed** by Codex during this review.
- Neither Tate's database nor private credentials were accessed.
- Reported test passes and numerical database results were treated as Tate's documented evidence, not independently reproduced.
- No live deployment, transport encryption, effective database grants, or complete accessibility behavior was independently verified.
- The review did not establish compliance with every Canvas requirement.
- Codex did not post comments, approve the PR, modify Tate's files, or merge anything.

## Reciprocal review and follow-up

- [x] Three comments published personally by Antonia and verified through GitHub.
- [x] Antonia's personal visual freshness-configuration check recorded.
- [x] AI assistance and the initially missed usability suggestion disclosed.
- [ ] Tate's response and any resulting changes verified.
- [ ] Tate's review of Antonia's PR #6 received and verified.
- [ ] Antonia's response to Tate's review documented.

At the November 29, 2026 check, PR #6 had no published discussion comments, inline review comments, or submitted reviews returned by GitHub. Therefore, Antonia's response to Tate's review remains **pending**; no completion is inferred from activity elsewhere.
