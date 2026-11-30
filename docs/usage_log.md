# Usage Log (Weeks 4–8)

Record each real website use and time the task while it happens. Do not estimate missing durations afterward.

**Evidence source:** Antonia supplied these two actual website sessions on November 27, 2026, and authorized their documentation. Codex formatted her observations; it did not perform the activities. These entries were documented after the sessions, not recorded contemporaneously with a timer. Exact task durations, confidence ratings, and wished-for information were not recorded or supplied and are marked accordingly.

**Website and scope:** [Pasto Property-Data Pilot](https://bsad6153-henao.onrender.com), deployed from `milestone-4`. These sessions evaluate property-data presentation and usefulness, not machinery maintenance.

| Date | What I was deciding | What I used on the site (views / chatbot / agent) | Time (min) | Did it help? Why or why not? | What I wished I knew | Confidence (1–5) |
|---|---|---|---|---|---|---|
| 2026-11-25 | Whether block 52001010300000150 could be a useful example for my project presentation. | Parcel–Building Coverage view and block filter. I observed 35 parcels, 68 building records, 27 parcels with matches, and 8 without returned matches. | Unavailable — exact task duration not recorded. | Yes. The filtered coverage information helped me evaluate the block as a potential presentation example. A final decision to select the block was not supplied. | Not recorded. | Not recorded. |
| 2026-11-27 | Whether the construction-category presentation made the comparison clear. | Construction Categories view and updated chart. I observed 995 conventional and 223 nonconventional building records. | Unavailable — exact task duration not recorded. | Yes. The corrected zero-based chart made the comparison clearer. This is a qualitative observation, not a measured accuracy or speed improvement. | Not recorded. | Not recorded. |

## Improvement identified through actual use

During Antonia's website review, she identified that the construction-category chart should start at zero. Codex implemented an explicit zero baseline after her approval. In the November 27 session, Antonia reported that the corrected chart made the category comparison clearer. This is user feedback followed by an observed presentation improvement; no timed before-and-after task comparison was performed.

## Usefulness and limitations

The first session shows that the block filter helped Antonia inspect a specific Pasto example. The second shows that the category view and corrected chart helped her compare the displayed record counts. These observations do not establish representative city coverage, correct current site conditions, occupancy, safety, or maintenance requirements. The 8 parcels without returned building matches cannot be classified as vacant from this evidence. Counts describe returned source records rather than verified separate occupied buildings.

The original business decision concerns machinery maintenance in Manizales. The approximately eight hours per week is her dad's estimate of recordkeeping and related review work, not a timed baseline for these website tasks or a separately measured complete maintenance review. These two Pasto sessions are different tasks, so they cannot demonstrate time savings against that estimate or establish the proposed 50% maintenance-review improvement.

## Missing measurement evidence

- Exact task durations were not recorded; no measured speed comparison is available.
- Confidence ratings and wished-for information were not supplied; neither has been inferred.
- These entries were documented retrospectively from Antonia's actual observations. They do not satisfy a requirement for contemporaneously timed entries if the rubric requires those.
- For future real uses, start a timer before the task, stop at the actual decision, and immediately record the duration and other required fields. Do not backfill these sessions with invented times or ratings.

**Notes on anything that went wrong, or that I did not trust:** The chart-baseline issue and its correction are documented above. No additional problem or trust assessment was supplied for these sessions.


## November 29 actual-use finding and verified chart improvement

**Evidence source:** Antonia reported a discrepancy during real website use on November 29, 2026: after selecting block 52001010300000150, the table showed **62 conventional and 6 non-conventional** building records, while the chart appeared to retain the overall **995 and 223** values. She observed it repeatedly in Safari. This is additional actual-use feedback; it does not replace the two earlier dated sessions or supply their missing measurements.

Codex implemented an approved shared-dataset/chart-key correction (`2521ca4`), but Antonia reported the discrepancy persisted after deployment. That correction was insufficient. The exact original frontend cause remains unconfirmed. The approved replacement (`a94a9fa`) generates a static PNG directly from the same filtered rows as the table. Its complete offline suite passed **31 tests**. The chart no longer offers interactive hover; the exact counts are printed above each bar.

Antonia personally checked the deployed replacement in Safari on **November 29, 19:39–19:40 Colombia time (UTC−05:00)**, equivalent to **November 30, 00:39–00:40 UTC**:

| Check | Actual observation | Usefulness |
|---|---|---|
| All blocks | Table and chart both showed 995 conventional and 223 non-conventional records. | Consistent overall category comparison. |
| Select block 52001010300000150 | Both showed 62 and 6; labels, bar heights, and zero-based axis updated correctly. | The chart now accurately represented the selected block in this test. |
| Return to All blocks | Both returned to 995 and 223. | Confirmed that the display also returned to the overall scope. |

This is an improvement identified during real use and subsequently verified by Antonia. It resolves the discrepancy observed in this specific test, without establishing a browser-specific root cause or comprehensive cross-browser correctness. SQL, caching, read-only access, and data limitations were preserved.

The reported clock window is **not a measured task duration**. Exact task time and confidence rating for this additional observation were not supplied here and remain unavailable. No speed, accuracy percentage, or machinery-maintenance time savings are inferred. The existing missing-measurement requirements and unrelated pending submission items remain unchanged.
