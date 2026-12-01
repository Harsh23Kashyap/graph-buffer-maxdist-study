# UI spec: LAC and the two MaxDist rules

## Audience and job
A database researcher (the paper's authors, or a reader who knows buffer managers) opens the page to see in under a minute what we reproduced from Figure 7a of the LAC paper, what differs when MaxDist follows the Section 3.4 text, and to check one cache size in detail.

## Visual direction
The research object is a buffer pool swept by a clock hand. GCLOCK and LAC both walk a ring of frames; LAC adds a scaled distance SET between 0 and 1 to each frame's weight. The page borrows from a clock face and a printed operator sheet: warm paper ground, ink text, one violet accent for the code rule. The bright element is the SET dial, a half clock arc from 0 to 1 with one needle per MaxDist rule for the chosen cache size. Under the Section 3.4 rule the needle sits on zero, which is the finding in one picture. Everything else stays quiet.

## Type pairing
Gill Sans (system, fallback Helvetica) for headings and labels at weights 400 and 500; Georgia for running text; Menlo for figures, rules and cache sizes with tabular numerals. Sizes: 15px labels, 17px body, 22px section heads, 30px page title.

## Palette with contrast
Light: text #1d1b22 on #f6f5f1 (15.6:1), muted #57535f (6.9:1), accent #624095 (7.2:1), text-rule series #7a7682 (4.1:1, UI only). Dark: text #ecebef on #16141b (15.4:1), muted #a9a4b3 (7.5:1), accent #b9a3e3 (8.2:1), text-rule series #8f8a99 (5.5:1). Full list in palette.json.

## Spacing
4px scale: 4, 8, 12, 16, 24, 32, 48. Section gap 48, card padding 16, list row height 44.

## Layout archetype
Clock-hand sheet. First screen: question, paper result, our finding and the control on the left, the SET dial for 10% cache on the right, one action (open the bench). Then the paper half beside our half under headings that name their setting. Then the cache-size bench: size list, evidence sheet, compare picker, export. One chart: four rows of GCLOCK over LAC ratios, three marks per row. Closed disclosures for methods, limits, evidence and sources.

## Signature visualisation
SET dial in SVG: a 180 degree arc with ticks at 0, 0.25, 0.5, 0.75 and 1, an accent needle for the code rule and a grey needle for the Section 3.4 rule, each labelled with its mean SET.

## Control states
Buttons and list rows 44px minimum, focus ring 2px accent with 2px offset, selected row has an accent left rule and aria-pressed, hover is a surface step, disabled is not used.

## Motion
One optional sweep: the Play button walks the dial through the four cache sizes once (4 steps, 1.2 s each), pausable, stops on hidden tabs, and under reduced motion jumps to the last step with the button hidden.

## Copy tone
Plain statements with denominators. The first screen leads with the question and what the paper showed. The text against code difference sits in our half, framed as a difference in setup.

## References used
1. A printed clock-face gauge: decided the half arc and ticks for SET.
2. Operator run sheets from mainframe printouts: decided the paper ground and Menlo figures.
3. Figure 7a of the LAC paper: decided the ratio chart axis (GCLOCK over LAC) and the four cache sizes.
4. The unslop signs list (Damir Sokolovsky, CC BY 4.0): decided one accent, hairlines, sentence-case labels.
