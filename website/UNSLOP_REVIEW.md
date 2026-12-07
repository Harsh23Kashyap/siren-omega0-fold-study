# Unslop review

Method: the audit and passes of Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), applied to the built site on 2026-12-02. Images looked at: 3 of the 3 allowed. These were qa/screenshots/desktop-home.png from the first QA run, qa/screenshots/phone-text-250.png from the same run (25,290 px tall, so it showed only the overall shape), and one composite of six crops at 200 percent text on a tablet and 250 percent text on a phone (top of page, case list, case panel), kept in private/notes/site-stage/.

## Direction

- Product: a study page that sets one claim from the SIREN paper beside one measured change to it, with the saved runs open for inspection.
- Character: exact, patient, a little photographic.
- World: a darkroom test strip, the same picture exposed in timed steps.
- Moment: the selected image's PSNR record, one line per network.
- Signature: the kept-share rule in the case list, ReLU P.E. at 0, SIREN at 1, the folded SIREN's tick at r and a dashed 0.5 mark.

## Signs found and what changed

| Sign | Where | Fix |
|---|---|---|
| Big empty corner in a split first screen | Desktop, left column ended about 400 px above the case viewer | Moved the three statements (replicated, extended and measured, the case viewer) into the left column; the left column now measures 1,048 px against the viewer's 1,116 px |
| Two filled buttons on one screen | "Inspect the 7 images" and "Play the 500 steps" were both dark filled | The link became an outlined secondary control; Play is the one filled button |
| One long left-aligned column with the right half of the page empty | Paper and extension sections on desktop | The paper half and our half now sit side by side on wide screens and stack below 64rem |
| Disclosures with no open or closed cue | Summaries lost their marker when set to flex | A small chevron on each summary turns when it opens |
| Chart labels below 11 px | Phone width, where the 640-unit chart renders near 360 px | Tick labels and line widths are drawn larger in chart units below 40rem; ticks measure about 11 px on a 390 px phone |
| Text that axe flagged: visible label differs from the accessible name | Case rows had an aria-label that did not contain the visible text | Removed the aria-label; the visible text names the row |

Signs checked and not present: no hue gradients, gradient text, glows or coloured shadows; no emoji; no uppercase tracked labels; weights 400 and 500 only; no exclamation marks or hype words; no looping or entrance animation (playback is user-started and finite); one accent, kept to the folded SIREN's lines and ticks, the headline figure and r, the selected row's bar, links and focus rings; numbers in one format with tabular figures; no placeholder data (every number comes from claims.json, structural ticks are in claims-allow.txt).

## Checklist

- Spacing on the 4 px scale, controls at least 44 px: yes.
- One tinted neutral ramp, three text roles, one accent with contrast checked in palette.json (28 of 28 pairs pass): yes.
- Template check: swapping the product name for another study's would leave the kept-share rule, the omega_0 copy and the PSNR record without meaning, so the screen does not fit another product.

## Result

After the fixes the full QA was rerun: 42 of 42 checks passed, Lighthouse localhost lab 100 performance, 100 accessibility and CLS 0 on mobile and desktop. The first run's failures (axe label mismatch on 7 nodes in 7 runs, the hidden status line counted as squeezed text, CLS 0.18 and 0.16) are kept in qa/history/.

Later on 2 December the accent moved from #a55852 to #a86464, a lighter and less saturated rose, and its text and dark-scheme steps moved with it (#844649, #d18d8c, #dca7a6). The review above was made on the earlier accent. After the change the full QA was rerun (42 of 42, palette 28 of 28 pairs) and desktop-home and desktop-dark from that run were opened. Both show the final desktop layout, and in both the ticks, the folded SIREN line, the headline figure and r still carry the one accent.

Not verified: a spoken screen-reader session and a usability session with people. The desktop layout after the fixes (statements in the left column, side-by-side halves, summary chevrons) and the larger phone chart labels were checked by measurement and by QA, not by a new image.
