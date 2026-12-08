# Unslop review

Reviewed against the Unslop signs list (Damir Sokolovsky, CC BY 4.0, commit 620163e) on the QA screenshots desktop-home.png, tablet-text-200.png and phone-text-250.png.

## Signs checked and found absent

- Surfaces and color: no gradients, glows, blobs or glass. One neutral paper ramp, one bottle-green accent used for filled cells and dots (full imputation won), the full-method bar and the two primary actions.
- Type: headings at weight 500 in Charter, sentence case, no uppercase tracked labels, no italics for emphasis, numbers in Menlo with tabular figures and one exponent format.
- Icons: none; no emoji.
- Copy: no greeting, hype or exclamation marks; labels and buttons have no trailing periods.
- Components: one chart, one series in two states (filled and hollow), muted grid, mono tick labels.
- Motion: one user-started, finite walk-through; no load animation, no hover scale.

## Signs found and fixed

- Spacing: the 20-cell treatment strip wrapped its last cell onto a second line in the saved sheet (desktop-home.png, first run). Fixed with a 20-column grid so the strip is one row at every width.
- Text at 250%: page edges and sheet padding scaled with the text and squeezed the heading and the error table into a narrow column (first QA run). Fixed with padding capped by viewport width, headings capped at a share of viewport width, and the error and compare tables stacking per row inside a container query.
- Hidden controls: the walk-through button stayed visible under reduced motion because the button display rule overrode the hidden attribute. Fixed with a global hidden rule.

## Left as is

- The released-code replay sentence (claim C7) appears on the first screen and again under the paper half, because the first screen and the setting-named section each need it.
- At 200% text on the tablet, the "What this page holds" list keeps two columns with a narrow value column; it reads, and QA's narrow-text check passes, so it was not changed after the final QA run.

## QA

First run: 34 checks passed, 6 failed (narrow text at 200% and 250%, overflow at 250%, reduced motion, Lighthouse CLS on mobile and desktop). After the fixes, the second run passed all 40 checks (qa/qa-report.json; the first report is in qa/history/).
