# UI spec: missing treatments and text-aware imputation

## Audience and job

A researcher in NLP or causal inference who knows the paper's Figure 5(a) and has a few minutes. The page has to tell them what the paper set out to show, what the released code gives when run today, what happened when we drew 100 fresh worlds from the same distribution, and let them open any one of those worlds and check it.

## Direction

- Product: a reading of one synthetic experiment, where a text classifier's treatment label is missing for some rows and three ways of filling it are compared against dropping those rows.
- Character: exact, patient, a little dry.
- World: a data sheet from a clinic or survey office, ruled rows, a column of treatment boxes, some ticked in ink and some left empty because the record was never coded.
- Moments: the hidden-share scatter of 100 worlds, and the treatment-cell strip on each world's sheet.
- Signature: hollow cells. A treatment the analyst cannot see is an empty dashed box; an observed one is a filled ink box. The scatter reuses it: a world where full imputation beat both baselines is a filled dot, the rest are hollow.

## Type pairing

Charter for headings (weight 400 and 500, sentence case), Gill Sans for running text and labels, Menlo for every number and seed, with tabular figures. All three are system fonts on macOS with stated fallbacks (Georgia, system sans, ui-monospace), so there is no font download.

## Palette with contrast

Declared in palette.json and checked by `prt contrast` (all 18 pairs pass). Light: page #f6f3ea, sheet #fffdf7, ink #1c201b (14.88 on page), muted #4a5148 (7.39), bottle-green accent #004818 (9.76). Dark: page #121512, sheet #1a1e1a, ink #e6e9e2, muted #b1b8ad, accent #7cc893. The accent marks only two things: filled cells and dots (full imputation won) and the primary action. Hairlines are the muted ramp at low opacity.

## Spacing

A 4px grid in rem (0.25rem steps), so the 200% and 250% text checks scale it with the type. Sheets pad 1.5rem, the page edge 1.5rem on phones and 2rem above 48rem. Space inside a group is half the space between groups.

## Layout archetype

Mask-sheet split. First screen: the question and what the paper showed on the left, one saved world drawn as a sheet on the right (its treatment strip and the four method errors), with one action, "Open the world bench". Then the paper half beside our half, each under a heading that names its own setting: "One fixed world: the released code" and "100 fresh worlds from the same distribution". Then one chart, then the bench, then closed disclosures for methods, limits, evidence, sources and licenses. Grid columns collapse to one column below 56rem and at large text.

LOCAL_STATUS.json sets sensitive_finding, so the first screen leads with the question and the paper's ordering, and the 46 of 100 count sits in the study half, framed as a difference in setup (one fixed world against fresh worlds).

## Signature visualisation

A scatter of the 100 worlds: x is the share of rows with a hidden treatment, y is log10 of full imputation's squared error. Filled dots are worlds where full beat both naive and no text; hollow dots are the rest. One series, muted grid, Menlo axis labels, no legend box: the caption carries the key. The selected world gets a ring. This is the only chart.

## Data on the page

Headline numbers come from claims.json through public/data.json (claim text and display values). The bench shows per-world values (seed, true effect, the four squared errors, hidden share, clipped share) projected from results/eval/runs.jsonl, which the separate validator passed (results/extension-validation.json), and build/check_projection.py compares each one back. The page shows no model-generated or scraped text, so nothing needs redaction.

## Control states

Buttons and selects at least 44px, a 3px focus ring in the text colour, pressed state by a surface step, disabled play when a walk-through has finished until Reset. World list filter: all, full won, full lost. Loading: a status line with aria-busy. Error: an explained message and a Retry button. Storage: the chosen world and filter are saved under `textcausal-bench`, read and written in try/catch.

## Motion

One walk-through on the chart: steps through the worlds in order of hidden share, 100 steps at 150 ms, user-started, pausable, resettable, and paused when the tab is hidden. Under reduced motion the Play button is hidden and the sorted list is shown at once. No other animation.

## Copy tone

Plain, sentence case, numbers with denominators, no exclamation marks. Labels without trailing periods. Each claim sits under the heading for the setting it describes.

## References used

1. The paper's Figure 5(a): decided the four method names and that the comparison is squared error against the true effect.
2. Paper survey and clinic intake forms with tick boxes: decided the hollow and filled cell signature and the ruled sheet surface.
3. Edward Tufte's dot plots with direct labels: decided one series, no legend box, caption as key.
4. Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided quiet chrome, one accent, no uppercase tracked labels, no glow.
