# Learning library quality baseline

This baseline preserves all production source, HTML, PDFs, and existing URLs. It is a read-only test suite, not a redesign or a media build.

## Run

Use Python 3.12, the pinned dependencies in `Mathematics/Torus-Knot/requirements.txt`, and DejaVu fonts (on Ubuntu, `fonts-dejavu-core`).

```sh
python -m pip install -r Mathematics/Torus-Knot/requirements.txt
python -m unittest discover -s tests -v
```

The reference baseline used NumPy 2.3.5 and Pillow 13.0.0 against main commit `ea7be4fad42c1b48f455e45d8bf90b327955cedc`: 22 tests, 17 passed, four expected failures, one skipped. The local source snapshot contained the actual text files; binary asset paths were checked against the repository tree, without reading their contents. CI checks the real checkout.

## Findings and disposition

| Area | Result | Follow-up |
| --- | --- | --- |
| Torus geometry | Closure, torus surface equation, periodicity, frame orthogonality, and 1080×1920 preview pass. | Preserve rendered output. Separate mathematical geometry from import-time rendering in a later branch. |
| Vertical tangent concern | For the current centerline, the horizontal derivative magnitude is at least 2(R−r) = 1.92; it cannot vanish. | A general-purpose frame API may support different curves, but this is not a confirmed defect in the current lesson. |
| Apollo scheduling | Both policies and CPU accounting across valid integer inputs 0–100 pass. | Explicitly reject negative or over-capacity interrupts and unknown policies; three expected-failure tests capture the present gaps. |
| Chaplin source checks | Hash algorithm and mismatch/missing-excerpt handling pass. | Preserve archival source and provenance. |
| Chaplin frames | The renderer accepts a truncated complete-frame stream; one expected failure. | Validate exactly 624 decoded frames before proceeding. |
| Chaplin verification | Mocked valid streams, silent audio, and wrong dimensions behave as expected. | Full real media verification is skipped unless both locally generated exports exist. No archive download or sound synthesis occurs in routine CI. |
| Learning Pages | Local links, local assets, and anchors pass. | A later accessibility review should use keyboard and assistive technology checks; this is not a WCAG certification. External destinations are excluded from this check. |

Expected failures represent known baseline gaps, not successful behavior. Fix them on a separately reviewed branch, then remove the corresponding expected-failure decorators. A new unexpected success deliberately fails unittest to make changed behavior visible.

## Next steps

1. Validate Apollo input and Chaplin decoded frames without changing the accepted inputs or media.
2. Isolate torus geometry from font and render setup, with portable paths and analytically validated derivatives.
3. Document the build environment, media provenance, and accessibility acceptance criteria.
4. Keep each existing Pages URL stable. Do not add generated videos or private research materials to this public repository.

## Phase 2: focused validation corrections

The follow-up branch adds explicit input-domain checks to the Apollo teaching model and validates the Chaplin decoded frame count and byte length before reshaping. It removes the four expected-failure markers and adds two additional rejection tests. Valid Apollo simulation results, torus rendering, all HTML and PDFs, published URLs, and media files remain unchanged. The original baseline above is retained for traceability. The media availability skip remains intentional.
