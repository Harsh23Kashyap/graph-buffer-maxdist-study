# Unslop review

Checked against the signs list in unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots opened: qa/screenshots/desktop-home.png (first QA run), qa/screenshots/phone-text-250.png and the top 2,400 pixels of qa/screenshots/tablet-text-200.png (second run). 3 of the 3 allowed.

## Signs found and fixed
- Chart labels scaled with the page width, so axis and row labels rendered at about twice the body size on desktop. Fixed: the chart is capped at 40rem wide.
- Hyphenation split words mid-line ("con-figurations", "check_ex-port.py"). Fixed: hyphens set to manual for copy and code.
- The comparison table pushed the phone page sideways at 250% text. Fixed: the table sits in a named, focusable scroll region.

## Signs checked and not present
- Surfaces and color: no gradients, glows or blobs; one accent (#624095) used for the code-rule needle and marks, the primary action and export.
- Type: headings at weight 500, sentence-case labels, no wide tracking, figures in Menlo with tabular numerals in one format.
- Icons: none; legend keys are flat dots.
- Copy: no greetings, exclamation marks or hype words; labels have no trailing periods.
- Components: one chart with three marks per row, no badges, no pills.
- Motion: one user-started, finite sweep over the four cache sizes; hidden under reduced motion.

## Kept on purpose
- The visible "Saved results loaded" status line under the kicker. Hiding it after load moved the page and failed the layout-shift check.
- Dial tick labels (0 and 1) and chart axis labels (1.0, 1.2, 1.4) are structural scale marks drawn in SVG, not results.

## Enlarged text
Tablet at 200% and phone at 250% read as one column with no squeezed text and no sideways scroll (QA checks pass on the final run).
