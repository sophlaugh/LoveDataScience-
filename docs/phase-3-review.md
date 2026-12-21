# Phase 3: accessibility and reproducibility

## Merge readiness and media verification

PRs #3 and #4 are still draft and stacked. The PR-triggered baseline and phase 2
runs completed successfully (46166416564 and 46166626149). Review in order;
the changes do not alter main until accepted.

On November 28, 2026, both existing local Chaplin masters were available and
`verify.py` passed for the original MP4 and QuickTime MOV. Both were 1080×1920,
24 fps, 26 seconds, H.264 with stereo 44.1 kHz sound; AAC (MP4) and PCM s16le
(MOV). Decoded RMS was −15.4 dBFS and peak −1.6 dBFS for both. The full phase 2
suite then passed all 24 cases locally (including real media). This verifies
the existing masters, not a fresh rebuild; neither video is added to Git.
Routine CI will continue skipping the real-media test when exports are absent.

## Accessibility audit and scoped implementation

All four pages have a main landmark and labeled native controls where used.
The shared stylesheet already has visible focus rules and a reduced-motion
override; the standalone Chaplin page did not have an explicit equivalent.
No page provided a first-focus keyboard bypass to the main content.

Add skip navigation with a focusable target on every page; preserve all
existing sections, educational copy, assets and URLs. The Chaplin page also
gets explicit focus and reduced-motion rules. Native range inputs remain
keyboard operable; the Torus canvas retains its existing accessible name,
fallback text and live winding status. The Apollo input retains its label
and live available-budget text.

Acceptance: first Tab reveals the skip link; Enter focuses the main landmark;
the link stays visually hidden when not focused. Check 390px and 1280px
viewports for document-level overflow and native sliders for keyboard changes.
A browser smoke test is provided for CI; browser execution was unavailable
locally because the Chromium executable was missing. These targeted checks
do not establish WCAG compliance. Manual screen-reader and zoom checks remain
future validation.

## Cross-platform plan

| Environment | Setup / acceptance |
| --- | --- |
| Linux | Python 3.12, pinned requirements, FFmpeg, DejaVu fonts; Chaplin additionally needs FluidSynth and TimGM6mb. Existing reference platform. |
| macOS | Python 3.12 virtual environment, FFmpeg and FluidSynth from a trusted package manager, install the specific DejaVu TTFs and SoundFont; set environment variables documented in Chaplin README. |
| Windows | Python 3.12 virtual environment, FFmpeg on PATH, FluidSynth DLL/discovery and explicit SoundFont/DejaVu paths; use PowerShell environment variables. |

Run the existing regression suite on the reference environment first.
The Torus renderer currently hardcodes a Linux font directory, unlike Chaplin.
A future portability PR should support LDS_FONT_DIR with an explicit missing-font
diagnostic and synchronize the embedded lesson code. Avoid claiming macOS
or Windows support until their preview and regression results are recorded.
Run a full media build only on request; compare frame dimensions, frame counts,
duration and decoded audio levels (not bit-for-bit equivalence across encoders).
Keep archival provenance and source SHA checks unchanged.

## Copilot workflow

GitHub.com: review stacked PRs and CI evidence. VS Code: open a scoped branch,
ask Copilot to review the relevant tests and code, and inspect every proposed
diff before acceptance. CLI: local test commands and read-only diffs with
reviewed tool approvals. Use the repository instructions and proposed
Learning Library QA agent for bounded, evidence-based review. The agent's
read/search scope is intentionally limited; a human executes missing test steps.
