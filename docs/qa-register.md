# LoveDataScience: permanent quality assurance register

**Purpose.** Preserve the integrity of the educational library through independently reviewable evidence. Update each entry after a substantive release; retain earlier evidence and link to the commit or run under review. A green workflow, a source inspection, an actual browser test, and a human learning exercise establish different things.

## Classification

Confirmed defects require the smallest evidence-supported correction. Material improvements address a concrete instructional or engineering deficiency. Verification gaps require additional observation. Optional enhancements are not publication blockers. Changes are not called verified until their acceptance criteria have been met.

## Register

| ID | Finding / acceptance criterion | Disposition and evidence |
|---|---|---|
| QA-01 | Explicit code/content licensing and third-party scope | Owner decision pending. No blanket grant adopted. Existing source-specific rights notices retained. |
| QA-02 | Responsive browser and keyboard: six viewport widths, all published HTML; conventional tables, visible focus, labeled images, no document overflow or JS page errors | Prior course browser checks verified in hosted logs. Expanded candidate smoke test; hosted execution pending. Manual screen-reader, contrast, zoom and real-device testing remain separate. |
| QA-03 | Reconcile stacked QA PRs #3–#6 without losing newer content | Integrated candidate based on main d90132c5a6a31ceb8acf7b0b138b819392b9a93c includes the four original commits; homepage conflict resolved using current content plus skip link. Old PRs retained pending owner review. Automated baseline: 27 passed, 1 optional generated-media skip. |
| QA-04 | Python/NumPy bridge, worked program, exercises, workbook and cross-platform setup | Candidate lesson at AI/Math-Behind-AI/prerequisites/. Three first-project tests passed locally; hosted new environment and notebook checks pending. |
| QA-05 | Obtain actual workflow logs and archive verifiable results | [Workflow evidence](qa-evidence/workflow-evidence.json) records step conclusions and selected relevant log lines from the two successful course runs and the Pages deployment. 84 numerical test executions passed; both notebook and browser jobs succeeded. Raw logs remain at Actions; archive intentionally excludes unrelated environment output. |
| QA-06 | Inventory historical plates, check source records, captions, declared rights, alt | [Historical plate inventory](qa-evidence/historical-plates.tsv): 15/15 have alt text and accessible linked source records. License link discovery is not a legal determination. Review the original terms for each image; older educational figures not part of this plate inventory. |
| QA-07 | Deployed internal links, anchors and downloads; record unavailable external destinations | Read-only deployed crawl via tests/audit_links.py; see audit evidence when available. Local static HTML links and anchors passed. |
| QA-08 | First-time learner setup with no unrecorded prerequisites | Local script execution confirms arithmetic and chart output. Hosted matrix tests are software verification, not human comprehension. [Learner trial protocol](learner-trial.md) is ready; authentic beginner participant results remain pending. |
| QA-09 | Independent Copilot reassessment with evidence trail | [Review prompt](copilot-review.md). Request an actual Copilot interaction from the owner; review report before release. No badge claim. |

## Workflow

Review the source and current deployed URLs at a pinned revision. Record observations, reproduce defects, implement the minimum correction on a reviewable branch, and rerun the relevant tests. Treat optional generated-media checks as skips rather than claiming a full rebuild. Keep CI read-only and do not alter published lesson paths. Merge only after owner approval and inspection of the integrated branch's CI. Record the actual deployment and post-deployment check. Keep personal Copilot telemetry and learning evidence distinct from repository quality.

Historical QA records: [baseline](qa-baseline.md), [phase 3](phase-3-review.md), [phase 4](phase-4-portability.md). Original pull requests: [#3](https://github.com/sophlaugh/LoveDataScience-/pull/3), [#4](https://github.com/sophlaugh/LoveDataScience-/pull/4), [#5](https://github.com/sophlaugh/LoveDataScience-/pull/5), [#6](https://github.com/sophlaugh/LoveDataScience-/pull/6).
