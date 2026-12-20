# Plan: precision without computation (Dec 2026)

**Question.** Could a non-programmable machine (levers, cams, templates, gears, worn-in bearings, lapping)
make the most precise vases (the "UnchartedX" set), however precise they are?
We need no claim about who made them or when: the paper shows feasibility, not history.

**Origin.** The user's disagreement with Mark Qvist (about 2023), whose analysis found geometric design in the
vases and expressed doubt that even modern CNC could replicate them. The user's counter-point: analogue
computers (Kelvin tide predictor, Michelson harmonic analyser) compute curves with no digital machine, and
precision comes from mechanics, not from computation.

## 1. The target: what any method must reach (from our measurements)

| feature | measured (UnchartedX set) | source |
|---|---|---|
| out-of-round (oval, 2 per turn) | 11-38 um, median 14; at the scanner floor | paper 1, modref/compare.txt |
| higher lobes (3+ per turn) | at or below scanner level | machine/lobes*.txt |
| profile: smooth, no flank dips | V-signs 0 of 4 | paper 2 / paper 3 |
| bore on the same axis as the outside | (fill in from bores / wall maps) | machine/findings_bores.md |
| Vase-1 ribs | rib and rim axis tilted ~0.45 deg to the body: separate set-up | vase1/README.md |
| design ratios | no pi / phi / simple-fraction rule beats chance (our test, 42 jars) | ratios/findings_ratios.md |
| scanner floor | ~6-15 um (machined references) | paper 1 section 3.7 |

Note: our ratio test does not support a fixed geometric design. That does not rule out a tunable machine
(section 3); it means the "settings" would not be special numbers like pi or phi.

## 2. Ways it could be done (all non-programmable)

| feature | candidate methods | precision comes from |
|---|---|---|
| roundness | spindle in worn-in bushings; lapping against a rotating lap; between-centres turning | averaging: errors wear out |
| smooth profile | template + follower (copy turning, as in Blanchard's 1818 lathe); swing-arm or radius bar; string-and-pin curves; profile scraper | the template, itself made by lapping or scraping |
| profile as a sum of curves | harmonic-synthesiser linkage (Kelvin, Michelson): pulleys and cranks add sine terms | gear ratios, crank lengths |
| bore on axis | drilling on the same spindle without re-chucking; tube drill with abrasive | sharing one axis |
| ribs, decoration | rose-engine cams (ornamental turning, 1500s on); index plate | cam shape, index steps |
| handles | second set-up with an index (our Petrie evidence suggests vertical passes) | indexing |
| surface finish | lapping and polishing with graded abrasive; tumbling | abrasive size |

Key references to obtain: W. R. Moore, *Foundations of Mechanical Accuracy* (1970);
C. J. Evans, *Precision Engineering: An Evolutionary View* (1989); Whitworth three-plate method;
Thomson (Kelvin) tide predictor (1872); Michelson & Stratton harmonic analyser (1898);
Holtzapffel, *Turning and Mechanical Manipulation* (ornamental turning).

## 3. The tunable-machine hypothesis (the user's idea)

One machine with a few related settings (swap a template, move a pivot, change a gear or crank) makes a family
of designs. That would explain why no two vases match.

**Testable predictions:**
1. **Few parameters.** Each profile fits a mechanism model with 3-6 parameters (e.g. a sum of a few sine terms,
   chains of circular arcs, or conic sections) to near the scanner floor, where a generic spline needs many more.
2. **Shared form.** All vases fit the *same* model; only the settings change.
3. **Stepped settings.** If settings come from gear teeth, holes or notches, the fitted values sit on steps
   (e.g. crank lengths in whole units, ratios of small whole numbers) rather than spreading smoothly.
4. **Linked settings.** Settings change together (one adjustment moves several features), visible as
   correlations between fitted parameters across vases.
5. **Contrast.** Handmade and Petrie vessels should fit these models worse, or with scattered settings.

**Data limits.** Only 3-5 usable UnchartedX vases. Add Maximus Energy (8) and the best Petrie and modern
machined vessels as a range. With so few, predictions 3 and 4 can only be weak. More scans would help most here.

## 4. Work plan

1. **Spec table.** Fill in section 1 completely from our results (bore offsets, profile residuals).
2. **Profile models.** Fit candidate mechanism models to each profile: (a) sum of sines, harmonic-synthesiser
   style; (b) chains of circular arcs (radius bar / compass); (c) conics (string and pins). Compare against
   splines using a penalised fit (AIC/BIC), with residuals measured against the scanner floor.
3. **Tunable test.** Predictions 2-5 on the fitted parameters, with shuffled and synthetic controls.
4. **Error budget simulations.** Simulate each mechanism with realistic flaws (bearing play, wear, template
   error, abrasive size, lapping time). Show which ones reach the section 1 numbers, and how fast. Include
   a simple lapping model to show roundness improving with time without any reference.
5. **Optional demonstration.** A small rig: lap a plaster or soft-stone part round, or copy a template with
   a follower, then scan it. A measured result would be the strongest evidence.
6. **Write-up.** Paper 4: "Precision without computation". Preprint first, as before.

## 5. Prior work (first search, Dec 2026)

- **Qvist 2023** (unsigned.io): geometric analysis of one vase; doubts CNC could replicate it. Argues design,
  not mechanism.
- **Fomitchev-Zamilov 2025** (npj Heritage Science / Maximus Energy): metrology; reads lathe marks and
  "advanced technique".
- **Vdovina / "Scientists Against Myths"**: hand-made replicas with sand or emery and a copper tube, high
  precision reached by hand (time: years per vessel).
- **Precision-engineering history** (Moore, Evans, Whitworth): accuracy bootstraps without references;
  not applied to these vases as far as found.
- **Not found:** any study that sets a measured precision spec for these vases and shows a specific
  non-programmable mechanism can reach it, or that tests a "tunable machine" family. This looks open.
  Needs a deeper search before writing (Google Scholar, ornamental-turning literature, analogue-computer
  history).

### Prior work, second search (19 Dec 2026)
- **Stocks** (Antiquity 1993; *Experiments in Egyptian Archaeology*, 2003, 2nd ed. 2022): 250+ reconstructed tools.
  A bow fails to turn vessel borers (inertia, sand friction). Vessels were shaped before boring. Copper tube + sand
  for coring. Hand-level tools, no mechanism aimed at micrometre precision.
- **The Egyptian "crank" drill** (forked shaft, two stone weights; Old Kingdom reliefs): debated whether it is a
  true crank (Hartenberg & Schmidt, *Technology and Culture*). A real ancient rotary mechanism we can model.
- **Petrie** argued Old Kingdom diorite bowls were truly turned (one bowl knocked off centre and re-centred).
- **Fomitchev-Zamilov 2025**: outsides turned against a grinding block, perhaps with a hand crank; insides by
  boring bars or grinding heads. Closest existing mechanism claim, with no error budget.
- **2026 claim** (interviews/blog): the most precise private vases are consistent with modern manufacture; the
  author crowdfunded lathe-turned replicas. Check source; relevant to the "who" question, not to ours.
- **Harmonic synthesisers** (Kelvin; Michelson, up to 64-80 terms; pin-and-slot cranks): well documented, but
  nobody has linked them to shaping vessels. Our first fits show a cosine series fits vase profiles badly, while
  chains of arcs fit well, which points toward radius-bar or template methods rather than a harmonic synthesiser.
- **Qvist "Abstractions Set in Stone"**: not found by search. Get it from unsigned.io directly.
- Still open: no study sets a measured spec and shows a named non-programmable mechanism reaching it.
