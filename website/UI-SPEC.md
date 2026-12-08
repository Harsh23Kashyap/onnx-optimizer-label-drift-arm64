# UI spec: DiTOX rank ledger

## Audience and job
A researcher in software testing for machine learning (the paper's own field) who wants to know, within one screen, whether the ONNX optimizer changed classifier outputs in our run, how many images that covers, and what one real comparison looks like. Second reader: a student checking our method before trusting the number.

## Direction
- Product: a one-off study page that checks one result of the DiTOX paper and lets a visitor inspect the saved per-image comparisons.
- Character: exact, patient, a little dry.
- World: a diff sheet on a lab bench. Two printouts of the same top-10 list, one from the original graph and one from the optimized graph, laid side by side with a ruler line joining each class to its rank.
- Signature visual: paired top-10 rank columns, original against optimized, one hairline per class joining its two ranks. Parallel lines mean the same order; a crossing line would mean a reorder. In our data no line crosses, and the page says so in words.

## Type pairing
Gill Sans (system, falls back to Seravek, then sans-serif) for headings at weight 400 and 500. Charter (falls back to Georgia, serif) for body text. Menlo (falls back to ui-monospace) for class indices, scores and file names, with tabular figures. Scale: 0.875, 1, 1.25, 1.6, 2.2 rem.

## Palette with contrast
Light: page #f7f6f2, surface #ffffff, text #1c1b22, muted #55535e, accent #3700a5, match mark #2f6b3a, chart line #8a8794. Dark: page #15141a, surface #1e1d25, text #ecebf0, muted #b3b1bd, accent #b9a6ff, match mark #8fd19e, chart line #7d7a88. Every pair and its ratio is in palette.json and passes `prt contrast`. The accent is used for the primary action and the one measured interval that answers the question; nothing else carries it.

## Spacing
A 4px base with steps 4, 8, 12, 16, 24, 32, 48. Sections separated by 48, groups inside them by 16 to 24. One reading column of at most 44rem; the workbench widens to 64rem.

## Layout archetype
Rank-ledger split. The first screen holds the question, the finding with its denominator, the control beside it, one saved example (the first cohort image) as a small rank ledger, and one action (open the workbench). Below it, two labelled halves: "The paper" (aim, method in plain terms, what we reproduced and how close we came) and "Our study" (the threading extension and its result). Then the single application view, the single measured chart, and disclosures for methods and limits, evidence, sources and licenses.

## Control states
Buttons and selects are at least 44px tall, with a 3px focus ring in the text colour. Pressed state on the model toggle uses aria-pressed and a filled surface. Disabled is never used; every control always works. Loading uses aria-busy on the status line; the error state explains what failed and offers Retry.

## Motion
One optional walk through the ten ranks of the chosen image, started by the visitor, finite (ten steps), pausable, stopped on hidden tabs. Under reduced motion the play button is hidden and all ten rows show at once. No load animation.

## Copy tone
Plain declarative sentences with counts and denominators. Every heading names the setting its claims belong to (model, thread setting, image set). The result that differs from the paper is stated as a difference in setup, in the study section, not as a headline.

## Redaction
The site shows class indices, softmax scores and image file names from Imagenette. No model-generated or scraped text, so there are no emails, phone numbers or personal names to redact; the evidence section says this.

## References used
1. Unslop signs list (Damir Sokolovsky, CC BY 4.0): kept to one accent, sentence-case labels, no gradients or glows, one chart with a single highlight.
2. The paper's Table 3 layout: informed the chart, which compares per-model rates against the reported rate rather than showing every pass.
3. A printed side-by-side diff: informed the signature rank ledger with joining hairlines.
4. Starter infrastructure from the private toolkit template: loading, Retry, storage-safe preferences and the provenance export, which this site styles but does not rewrite.
