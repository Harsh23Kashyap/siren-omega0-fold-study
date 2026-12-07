# UI spec: SIREN and its factor of 30

## Audience and job

Readers in neural fields and computational imaging, including the paper's authors. In under a minute they should learn what Figure 1 of the SIREN paper showed, what we reproduced, what we changed (omega_0 moved from the forward pass into the stored weights), and how much of SIREN's 500-step lead was left. Then they should be able to open any of the 7 cohort images, read its saved PSNR record, compare it with a second image and download a record that a bundled checker accepts.

## Direction

- Product: a study page that sets one claim from a NeurIPS paper beside one measured change to it, with the saved runs open for inspection.
- Character: exact, patient, a little photographic.
- World: a darkroom test strip. The same picture is exposed in timed steps and each step is judged by how much detail it holds. Here the picture is a 128 by 128 image, the timer is 500 Adam steps, and the step size is the thing we changed.
- Moment: the PSNR record of the selected image, one line per network, drawn on a quiet grid.
- Signature: the kept-share rule. Each image gets a short rule that runs from ReLU P.E. (0) to SIREN (1) at step 500, with the folded SIREN's tick at its kept share r and a dashed mark at 0.5, the line the protocol fixed for its call. It appears only in the case list.

## Type pairing

Sukhumvit Set for headings and text (a macOS system face with open, even shapes that read well at small sizes), with Avenir Next and the system sans as fallbacks. PT Mono for step counts, dB values and r, with Menlo as fallback. Weights 400 and 500 only, sentence case, tabular figures. Headings take size, not weight.

## Palette and contrast

One neutral ramp tinted slightly toward fixer grey, not cream, and one accent, a muted safelight rose (#a86464), that marks only the folded SIREN, our arm. Text that needs the accent uses the darker #844649. Every pair below is in palette.json and checked with `python3 -m prt contrast`.

| Role | Light | Dark | Contrast (light, dark) |
|---|---|---|---|
| Page | #f2f3f1 | #171a1c | |
| Panel | #e6e8e4 | #22272a | |
| Ink text | #1f2326 | #e6e8e4 | 14.22, 14.18 |
| Secondary text | #454c52 | #b8bec2 | 7.83, 9.31 |
| Muted text | #545c62 | #9aa2a7 | 6.13, 6.74 |
| Accent text | #844649 | #dca7a6 | 6.39, 8.43 |
| Folded SIREN line | #a86464 | #d18d8c | 4.04, 6.58 |
| ReLU P.E. line (dashed) | #6b7379 | #8c959b | 4.33, 5.73 |
| SIREN line | ink | ink | 14.22, 14.18 |

The chart tells arms apart by line style as well as colour: SIREN solid ink, folded SIREN solid accent, ReLU P.E. dashed grey, and on astronaut the folded SIREN at 30 times the step dotted rose, drawn on top so it shows where it meets the SIREN line.

## Spacing

A 4px grid: 4, 8, 12, 16, 24, 32, 48, 64. Controls are at least 44px tall. Space inside a group is smaller than space between groups (8 or 12 inside, 32 or 48 between sections). Reading width is capped at 68ch.

## Layout archetype

Test-strip split. The first screen has two columns on desktop. The left column holds the question, what the paper showed, our result with its denominator, the control result and one action. The right column holds the case viewer, opened on coffee, the image whose kept share is closest to the cohort mean. Below the first screen: the paper half (method and reproduction) and our half (extension, mechanism check), each under a heading that names its own setting, then disclosures for the case viewer, methods and limits, evidence, what was not run, and sources and licenses. On tablet and phone everything stacks in reading order, and the case list rows wrap so the rule sits under the name at 200 and 250 percent text.

## Signature visualisation

The kept-share rule, drawn in SVG from data.json. Domain -0.1 to 1 so astronaut's r of -0.02 sits just left of the ReLU P.E. end. End ticks in muted ink, the 0.5 mark dashed, the folded SIREN tick in the accent. The r value sits beside it in PT Mono, taken from claim C3.

## Control states

- Case rows: buttons with aria-pressed. Idle on the page colour, hover a panel step, selected a panel step with a 2px accent bar on the start edge, focus a 3px accent ring.
- Compare select: native select with a visible label; choosing an image shows a two-column comparison table; "None" hides it.
- Play button: "Play the 500 steps" becomes "Pause" while playing. The status line says playing, paused or done.
- Export button: one secondary button. The download is a JSON record with provenance.
- Loading: "Loading saved results" with aria-busy. Error: a sentence and a Retry button.

## Motion

Playback is the only motion. It is started by the visitor, finite (11 saved checkpoints, 0 to 500 in steps of 50, 450 ms each), pausable, and it pauses when the tab is hidden. Under reduced motion the Play button is hidden and the full record is drawn at once. No entrance animation, no hover movement; colour transitions of 120 ms on controls only.

## Copy tone

Plain and specific. Every number on the page comes from claims.json (in the built HTML or through data.json); axis ticks and checkpoint steps are structural and listed in claims-allow.txt. Each claim block names its claim id and evidence label. No exclamation marks, no hype, no trailing periods on labels and buttons.

## References and the decision each informed

1. SIREN, arXiv 2006.09661v1, Figure 1: PSNR against iterations with a zoomed panel for the first 500. Informed the one measured chart, a PSNR record over steps with one line per network.
2. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md and references/signs.md. Informed quiet chrome, one accent per chart on the thing that matters (our arm), neutral steps for the other lines, and the audit recorded in UNSLOP_REVIEW.md.
3. The /ui skill's design-lead method: a token system critiqued against defaults before code. It ruled out cream with a terracotta accent and a high-contrast serif, one of the default looks, in favour of a cool paper grey and a muted rose.
4. The package standard's website section. Informed the first-screen contents, the disclosures and the export with provenance.
5. The site starter's base.css. Informed the stacking grids and scroll regions that hold at 200 and 250 percent text.
