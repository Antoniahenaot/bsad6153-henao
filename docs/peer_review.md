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
- [x] Tate's published replies and merged source changes inspected December 2; tests/deployment not independently executed.
- [x] Tate's reciprocal review and four inline comments received and inspected December 2.
- [x] Antonia-approved replies published under all four review comments; see the dated evidence below.

At the November 29, 2026 check, PR #6 had no published discussion comments, inline review comments, or submitted reviews returned by GitHub. Therefore, Antonia's response to Tate's review remains **pending**; no completion is inferred from activity elsewhere.


## Reciprocal review and approved decisions — December 2, 2026

Tate submitted a COMMENTED review of [Antonia's PR #6](https://github.com/Antoniahenaot/bsad6153-henao/pull/6) at December 2 01:42:12 UTC (December 1 20:42:12 Colombia time), against d8aef65. This is feedback, not an approval or request-changes decision.

| Published comment | Decision and evidence |
|---|---|
| [Separate freshness](https://github.com/Antoniahenaot/bsad6153-henao/pull/6#discussion_r4763470219) | Valid reliability concern; accepted. Separate cached read-only freshness retrieval and an explicit warning preserve historical views when their own queries succeed. Offline UI failure/recovery test passes. Production behavior remains unverified. |
| [Individual categories](https://github.com/Antoniahenaot/bsad6153-henao/pull/6#discussion_r4763485116) | Valid principle, already substantially covered; no duplicate test. Existing filter-aware test checks 995/223 → 62/6 → 995/223 and table/image agreement. Earlier live SQL and Safari observations are separate evidence. |
| [Cache expiry/recovery](https://github.com/Antoniahenaot/bsad6153-henao/pull/6#discussion_r4763500482) | Valid gap; accepted controlled offline tests for 600-second TTL and query failure→success across all three cached functions. No production failure or ten-minute wait. |
| [Mobile readability](https://github.com/Antoniahenaot/bsad6153-henao/pull/6#discussion_r4763519781) | Valid potential concern; layout changes deferred until Antonia checks her phone. Desktop narrowed-window evidence is not mobile-device verification. |

Codex implemented the approved changes and ran **34 passing offline tests** (24 app, 10 sync). Antonia approved the decisions; no review replies have been posted by Codex or confirmed as posted by Antonia. Her published response remains pending.

## Tate's replies and independently inspected fixes

Tate's PR #7 is merged. On December 2, Codex inspected source and tests at `f9703673aec03839c7b0bf9e4aa0767aa6f41bd3`, without running Tate's code/tests or accessing his database.

| Published response | Source evidence inspected | Limits |
|---|---|---|
| [Freshness setting](https://github.com/tatecuffy/bsad6153-cuffy/pull/7#issuecomment-7340333560), December 2 09:04:24 UTC | app/dashboard_data.py lines 92–109 reads/validates FRESHNESS_HOURS with 24-hour fallback; app/streamlit_app.py lines 44–45 uses it; tests/test_dashboard.py lines 70–87 tests fallback and six-hour boundary. | Implementation confirmed by source/test inspection, not independent runtime/deployment testing. |
| [Unused prompts](https://github.com/tatecuffy/bsad6153-cuffy/pull/7#issuecomment-7340333945), 09:04:25 UTC | render.yaml lines 12–18 now includes only Python, freshness, and private reader URL; tests/test_dashboard.py lines 154–167 unsets the unused variables and checks rendering/warnings. | Source prompts removed; actual Render environment not inspected. |
| [Country selector](https://github.com/tatecuffy/bsad6153-cuffy/pull/7#issuecomment-7340334358), 09:04:26 UTC | app/streamlit_app.py lines 129–134 excludes the first country, preserves a valid selection or chooses an eligible default. tests/test_dashboard.py from line 169 covers defaults/transitions. | Tests inspected, not executed. Not independent human discovery. |

These observations supersede the historical November 29 absence-of-feedback statement. The initial Codex review missed the selector opportunity, identified with ChatGPT assistance; independent human discovery remains unestablished. Antonia's reply and phone verification remain pending. The revised instructor deployment rules accept any branch/free Render URL; custom domains and Student Developer Pack enrollment are not mandatory.


## Antonia's desktop follow-up — December 2, 2026

Antonia personally checked the deployed website in desktop Safari at **15:10–15:20 Colombia time (20:10–20:20 UTC)**. For block 52001010300000150, she observed **35 parcels, 68 building records, 27 matched parcels, 8 unmatched parcels, and categories 62/6**. All blocks showed **500 parcels, 1,218 building records, 422 matched parcels, 78 unmatched parcels, and categories 995/223**. Table and chart agreed after filter changes. The green freshness banner displayed **December 2, 03:12 UTC**, approximately **17 hours old**. Detailed evidence is in [app_verification.md](app_verification.md).

These observations verify normal desktop behavior, not the freshness-failure path or real-time cache expiry/recovery in production; those have controlled offline test evidence. Mobile-device readability remains unverified and the layout is unchanged. The local public caption now reflects the instructor's acceptance of deployment from any branch; that wording is not yet deployed. Four response drafts were prepared for Antonia's review, but no replies have been posted or confirmed. Her published response remains pending.


## Published responses — December 2, 2026

With Antonia’s explicit approval, Codex posted the four approved replies directly under Tate’s corresponding review comments. Earlier statements that replies were pending describe the status before this publication.

| Topic | Published reply | UTC timestamp |
|---|---|---|
| Freshness separation | [Reply](https://github.com/Antoniahenaot/bsad6153-henao/pull/6#discussion_r4775532602) | 2026-12-02T20:25:43Z |
| Individual category counts | [Reply](https://github.com/Antoniahenaot/bsad6153-henao/pull/6#discussion_r4775533180) | 2026-12-02T20:25:45Z |
| Cache expiry and recovery | [Reply](https://github.com/Antoniahenaot/bsad6153-henao/pull/6#discussion_r4775533591) | 2026-12-02T20:25:47Z |
| Mobile readability | [Reply](https://github.com/Antoniahenaot/bsad6153-henao/pull/6#discussion_r4775534104) | 2026-12-02T20:25:50Z |

The replies distinguish the 34 passing offline tests from Antonia’s normal desktop Safari observations. Mobile-device readability and production failure testing remain unverified; no layout change or induced production failure is claimed.
