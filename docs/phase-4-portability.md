# Phase 4: portability and verified accessibility follow-up

Phase 3 was independently reassessed. Both its push and pull-request Actions
runs (46169887950 and 46169891315) finished with success; their baseline and
browser-smoke jobs each passed. The browser checks describe targeted behavior,
not a comprehensive accessibility certification.

## Implemented changes

- The Torus renderer now accepts LDS_FONT_DIR, preserving its Linux default.
  Path joining supports spaces and requires no trailing slash. Missing fonts
  raise a diagnostic before rendering; no substitute font changes the artwork.
- The downloadable source and embedded HTML source are synchronized and
  regression-tested. The original PDF is retained; the lesson and README
  disclose that its printed source listing predates this configuration option.
- The browser smoke test now asserts that the skip link is outside the visible
  viewport before keyboard focus, as well as visible and usable after focus.
- Copilot instructions distinguish new local output from intentionally published
  assets.
- Add read-only macOS/Windows regression jobs using Python 3.12 and the
  DejaVu fonts bundled in the pinned Matplotlib test dependency (3.10.8).
  Matplotlib is a test-only font provider, not a renderer dependency.
  The existing Ubuntu baseline and browser smoke remain.

## Local verification

Linux: 28 regression cases passed, including both original Chaplin media
masters. The three added tests exercise a real alternate font directory
containing spaces, an actionable missing-font error, and exact embedded
source parity. With the same Linux fonts and numerical environment, the
raw RGB preview at t=1.4 s has the same SHA-256 before and after the change:

```
46eccc3a3cd88beecb46f9de0a5600e3a1878d08ea10590341d40b9398fc589f
```

This establishes preview pixel identity in the local reference environment,
not all frames or cross-platform byte identity. The newly added browser
assertion awaits CI because the local Chromium executable is unavailable.
macOS and Windows runner results must be checked before claiming portability
there; full media builds still require additional external tools, and
generated master verification skips when the files are absent.

No main-branch update, Pages deployment, media regeneration or full
cross-platform media build was performed.
