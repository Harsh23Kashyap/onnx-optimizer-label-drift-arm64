# Unslop review

Checklist: Unslop signs list by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screens looked at: qa/screenshots/desktop-home.png (first QA run), tablet-text-200.png and phone-text-250.png (second run). Three screenshots in total.

## Direction
- Product: a one-off study page that checks one DiTOX result and lets a visitor inspect the saved per-image comparisons.
- Character: exact, patient, a little dry.
- World: a diff sheet on a lab bench, two printouts of one top-10 list side by side.
- Bright element: the rank ledger, two columns of class indices joined by hairlines.

## Signs found and fixed
- Chart row labels were cut off at the left edge of the interval chart (desktop-home). Fixed: labels moved to a left gutter and the axis rescaled, so every label shows in full.
- Automatic hyphenation split model names and the interval sentence ("ResNet50-caf-fe2", "in-terval") in the first screen. Fixed: hyphenation turned off for the finding, the lede, the control line, the example note and the case verdict.
- The play button stayed visible under reduced motion because the button display rule overrode the hidden attribute. Fixed with a global hidden rule.
- At 250% text the headline and the bold count were squeezed into a narrow column. Fixed: headline sizes capped against viewport width, side padding set in pixels and viewport units, and the bold run shortened to the count itself.

## Signs checked and absent
- Surfaces: one neutral page and one white surface, no gradients, glows, blobs or glass. The accent appears on the main action, the bold count, the primary interval and the download button.
- Type: headings at weight 400 and 500, sentence case labels, no wide-tracked uppercase, one number format per column with tabular figures.
- Icons: none; the wordmark mark is a flat outlined square.
- Copy: no greetings, exclamation marks, hype words or fake data; every count has its denominator.
- Components: one chart with one highlighted series, no badges or pills.
- Motion: one visitor-started, finite walk through ten ranks; no load animation.

## Template look
The layout is a split first screen with the rank ledger at the side, not a centred hero; the palette is warm paper with an ink indigo accent, chosen from the registry gap rather than a default.

## Not verified by eye
The phone screenshot at 250% text is 390 by 25884 pixels and was too thin to read at the size it was shown. The automated checks on it passed (no horizontal overflow, no squeezed column), but no one has looked at that layout closely.
