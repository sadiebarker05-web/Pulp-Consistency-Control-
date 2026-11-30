# Build Plan — Pulp Consistency Control
## A Beginner-First Interactive Website for a Recycled Paper Mill

**Repository:** https://github.com/sadiebarker05-web/Pulp-Consistency-Control-
(verified empty, 30 Nov 2026)
**Status:** Plan for approval — no site code will be built until Sadie approves this plan.
**Relationship to the BODE site:** None in look or structure. This is a separate
assignment, a separate repository, and a deliberately different, more
professional design.

---

## 1. Purpose and audience

### 1.1 Purpose
Teach process dynamics and feedback control through one real, complete
example: controlling pulp consistency in a recycled paper mill by adjusting
dilution-water flow. A visitor who knows nothing at the start should leave
able to explain, in their own words:

1. What consistency is and why a mill must control it.
2. How a recycled fiber line works, step by step, and why each step exists.
3. Why consistency does not respond instantly when the water valve moves
   (mixing lag, changing chest volume, dead time, measurement noise).
4. What feedback control is, and how proportional, integral, and derivative
   action each change the response.
5. How to judge a response using overshoot, settling time, and steady-state
   error.
6. What goes wrong in a real mill, expressed as control problems — sensor
   faults, valve saturation, disturbances, changing dead time, and noise.

### 1.2 Audience assumption
**Assume the audience knows nothing.** No prior knowledge of paper making,
mass balances, transfer functions, or control theory is assumed. Every
technical term is defined in plain language at first use, used consistently
afterwards, and collected in a glossary. Equations are always introduced
*after* the idea they describe, never before.

### 1.3 Learning flow principle
The main page reads in the order a beginner needs it:

> Plain idea → picture/diagram → what changes and why → simple model →
> try it in the simulator → read the result → test understanding

No section requires knowledge from a later section.

---

## 2. Design specification — professional, not BODE

| Element | Specification |
|---|---|
| Overall feel | Clean, industrial, professional. Like a well-designed engineering textbook / technical training site. |
| Background | White and very light slate. No gradients as decoration. |
| Primary colours | Deep navy (#1B2A4A) for headings, slate grey for body text |
| Process colour | Teal (#0F766E) for process flow, equipment, and the consistency trace |
| Control highlight | Amber (#D97706) **only** for the control loop: sensor, controller, valve, setpoint line. Amber always means "control" — this is a teaching device, not decoration. |
| Warning / fault | Muted red, used only for faults, saturation, and out-of-spec regions |
| Typography | One clean sans-serif throughout. Large, clear section headings. Body text at a comfortable reading size with generous line spacing. |
| Charts | White background, light gridlines, labelled axes with units on every axis, a legend on every multi-line chart. Semantic colours only: teal = consistency, blue = water flow/valve, amber dashed = setpoint, red shading = out of spec. |
| Layout | Single readable column (max width ~960px) with full-width diagram and chart blocks. Left-aligned text. Numbered sections with a table of contents at the top that shows progress through the lesson. |
| Explicitly excluded | The pink/purple palette, playful styling, hidden code on the main page, abbreviations in quiz answers, and any assumption of prior knowledge. |
| Accessibility | All colour-coded information is also labelled in words (colour is never the only signal). Full words, not abbreviations, in all questions and answers. Sufficient contrast for all text. Diagram steps are readable as a text list if the graphic does not load. |

---

## 3. Technology and repository structure

Same proven deployment route as before, different presentation:

- **Format:** One Marimo notebook application, code hidden on the main tab,
  exported to static WebAssembly and published with GitHub Pages via a
  GitHub Actions workflow in this repository.
- **Repository:** `sadiebarker05-web/Pulp-Consistency-Control-`
- **Planned files:**

```
Pulp-Consistency-Control-/
  pulp_consistency_app.py     # the Marimo application (all three tabs)
  requirements.txt            # marimo + plotting dependencies, pinned
  README.md                   # what the site is, how to run it locally
  BUILD_PLAN.md               # this plan, committed for the record
  assets/
    mill_flow_diagram.svg     # the detailed process diagram (Section 5)
    control_loop_diagram.svg  # standalone feedback-loop diagram (Section 6)
  .github/workflows/pages.yml # GitHub Pages deployment (added by repo owner
                              # if the GitHub App cannot create workflows —
                              # same constraint encountered on the BODE repo)
```

- **Publishing target:** `https://sadiebarker05-web.github.io/Pulp-Consistency-Control-/`
  (to be verified after the first successful Actions run — not assumed).
- **Local run:** `pip install -r requirements.txt` then
  `marimo run pulp_consistency_app.py`

---

## 4. Site architecture — three tabs

### Tab 1 — Learn & Simulate (main tab)
Sections in order (see Sections 5–9 of this plan for full specs):
1. Title and one-paragraph introduction
2. What is consistency? (beginner primer)
3. Process overview — the detailed mill flow diagram
4. Why control is needed, and what feedback control is (beginner primer)
5. The model — inputs, outputs, assumptions, equations
6. Interactive simulator
7. Results — plots and performance measures explained
8. Summary — what the visitor has learned (short recap, no quiz here)

### Tab 2 — Practice: What Can Go Wrong in a Real Mill
A short quiz (6 questions, spec in Section 10). Every question is a realistic
mill failure rewritten as a control-systems question. Full-word answers only.
Each answer gives immediate feedback with a short explanation that points
back to the simulator ("try this: set the noise high and use derivative
action").

### Tab 3 — Code ↔ Concepts
All of the code, in reading order, each block paired with the concept and
formula it implements (spec in Section 11). Nothing on the main tab depends
on this tab; it exists so a reader can see exactly how the formulas become
a working simulation.

---

## 5. Section spec — Process overview and the detailed diagram

### 5.1 Diagram layout
- Horizontal flow, left to right, 9 steps, drawn as clean equipment blocks
  with arrows showing stock flow.
- A consistency trajectory strip runs above the flow, showing the headline
  story: **~14% at the pulper, diluted through the process, controlled to
  3.0% at the paper machine.**
- Step 8 (dilution and consistency control) is visually highlighted, and
  the feedback loop is drawn above it in amber: consistency sensor after
  the mixing point → controller → dilution-water valve before the mixing
  point, with the setpoint (3.0%) entering the controller.
- Each step is selectable (click/tap; hover on desktop). Selecting a step
  shows its explanation snippet below the diagram. All nine snippets are
  also printed as a numbered list below the diagram so the content is
  complete without interaction.
- A one-line takeaway sits under the diagram:
  *"Everything before step 8 creates variability. Step 8 is where control
  fights it."*

### 5.2 The nine steps — final snippet text (to be used verbatim)

**Consistency trajectory:** Pulper ~14% → Cleaning/Screening ~5–6% →
Thickener back up to ~8% → Stock chest → **Diluted and controlled to 3.0%**
→ Paper machine.

1. **Recycled paper receiving and conveyor**
   Why it is needed: Old boxes, office paper, and newsprint arrive in bales
   containing plastic, tape, and metal. Sorting here stops the worst
   contaminants before they can damage equipment downstream.
   If skipped: Damage and jams later — a problem no controller can fix.

2. **Hydrapulper — consistency is high here (~14%)**
   Why it is needed: A large tank with a powerful rotor tears the bales
   apart in water into individual fibres. It works best thick, around
   12–15% consistency, because fibre-on-fibre friction helps pull the
   paper apart.
   Key idea introduced: Consistency = percentage of fibre by weight.
   14% means 14 units of fibre in every 100 units of slurry. Thick is good
   for pulping but impossible to pump far or form into paper, so dilution
   from this point on is unavoidable.

3. **High-density cleaning**
   Why it is needed: The thick stock is spun in a cyclone. Heavy material
   (staples, sand, glass) is thrown outward and rejected; the fibre stays.
   If skipped: Heavy debris wears pumps, plugs screens, and puts holes in
   the finished sheet.

4. **Pressure screening**
   Why it is needed: Stock, now diluted to about 5–6% so it can flow
   through fine slots, passes a slotted basket. Good fibres pass; large
   flakes, plastic, and un-pulped bundles are rejected for re-processing.
   If skipped: Lumps reach the paper machine — poor sheet formation and
   sheet breaks.

5. **Low-density (forward) cleaning**
   Why it is needed: A second set of smaller cyclones at lower consistency
   removes fine sand and dirt the screens missed. Recycled fibre is
   especially dirty, so mills need both cleaning stages.
   Control link (first mention of a disturbance): Cleaner rejects change
   the flow arriving downstream. Anything upstream that changes what
   arrives at the chest is called a *disturbance*.

6. **Thickener / washer**
   Why it is needed: A rotating drum removes water (with dissolved ink and
   ash), raising consistency back up to about 8%. The mill can then store
   concentrated stock and dilute it *deliberately* in the next step,
   instead of accepting whatever consistency upstream happens to deliver.
   Key idea: Consistency does not only go down. Thickening is what gives
   the controller room to act.

7. **Blending / stock chest — the level changes here**
   Why it is needed: A large agitated tank holding hours of stock. It
   smooths out the variability between recycled bales and feeds the rest
   of the mill steadily.
   Dynamics link: The agitator justifies the *perfect mixing* assumption —
   consistency is the same everywhere in the chest. The chest volume is
   also why the process is slow: the larger the volume in the chest, the
   slower consistency responds to any change in water flow. When inflow
   and outflow differ, the level — and therefore the volume and the
   response speed — changes.

8. **★ Dilution and consistency control — the highlighted step**
   Why it is needed: Thick stock (~8%) leaves the chest and dilution water
   is added through a control valve to reach the target of 3.0%. A
   consistency sensor in the pipe after the mixing point measures the
   result and reports it to the controller.
   The loop, in plain words: *Measure the consistency → compare it with
   the 3.0% setpoint → if it is too thick, open the water valve more; if
   too thin, close it → measure again.* This repeating cycle is feedback
   control, and it is the subject of the rest of this site.
   If uncontrolled: Every change in bale quality, cleaning, and thickening
   upstream passes straight through to the paper machine.

9. **Machine chest and paper machine**
   Why it is needed: Holds the finished 3.0% stock and feeds the paper
   machine steadily, buffering it against short upsets.
   If consistency is wrong here: Too thick gives a heavy, uneven sheet
   and sheet breaks. Too thin gives a weak sheet, wastes fibre, and forces
   the machine to remove excess water.

---

## 6. Section spec — Beginner primers (before any equations)

### 6.1 What is consistency?
- Definition in one sentence, the 14% worked example from step 2, and a
  simple visual: two beakers, one thick (hard to pour/stir), one thin.
- Why 3.0% is the target for this site: thin enough to pump and form an
  even sheet, thick enough not to waste water and fibre. (Stated as this
  mill's design target for teaching purposes.)
- Glossary box #1: consistency, stock, slurry, fibre, dilution.

### 6.2 Why control is needed / what is feedback?
- Story first: a bad bale raises incoming consistency; without control the
  sheet goes off-spec; with control the valve compensates before the
  machine sees most of it.
- Standalone feedback-loop diagram (sensor → controller → valve → process
  → sensor), every element labelled with its mill example.
- Glossary box #2, each term defined with the mill example attached:
  setpoint (3.0%), measured value, error (setpoint − measured value),
  manipulated variable (dilution-water flow), controlled variable
  (consistency), disturbance (incoming consistency or stock-flow change),
  feedback, open loop vs closed loop.
- Manual vs automatic: the simulator first lets the visitor *be* the
  controller in manual mode, then hands over to automatic control. This
  ordering is deliberate — feeling the lag in manual mode is the lesson.

---

## 7. Section spec — The model

Presented in three layers: words, then balances, then the controller.
Every symbol is defined in a table before it is used in an equation.

### 7.1 Variables table (final defaults and ranges)

| Symbol | Meaning | Units | Default | Simulator range |
|---|---|---|---|---|
| C_in | Consistency of thick stock entering the dilution step | % | 8.0 | disturbance steps 6–10 |
| C | Consistency in / leaving the chest (perfect mixing) | % | 3.0 (start at setpoint) | result |
| C_meas | Measured consistency (delayed, noisy C) | % | — | result |
| C_sp | Consistency setpoint | % | 3.0 | 2.5–3.5 |
| F_s | Thick-stock flow into the dilution step | L/min | 100 | disturbance steps 80–120 |
| F_w | Dilution-water flow (manipulated variable) | L/min | solved at start* | valve-limited, §8.3 |
| F_out | Flow out of the chest to the machine chest | L/min | F_s + F_w | result |
| V | Stock volume in the chest | L | 2,000 | changes with level |
| V_min / V_max | Chest level limits | L | 800 / 3,200 | fixed |
| θ (theta) | Dead time: transport + sensor delay | min | 0.5 | 0–2.0 |
| σ (sigma) | Measurement noise standard deviation | % points | 0.03 | 0–0.15 |
| e | Error = C_sp − C_meas | % points | — | result |

\* Starting condition is steady state at the setpoint: with F_s = 100,
C_in = 8%, C = 3.0%, the fibre balance gives F_w = F_s·(C_in − C)/C =
100 × 5/3 ≈ 166.7 L/min. This calculation is shown on the page as the
first worked example — it is the steady-state dilution equation:
**C = F_s·C_in / (F_s + F_w)**, because water contributes flow but no fibre.

*Consistency check on the trajectory:* the pulper (14%) and cleaning
stages are context in the diagram; the *modelled* unit is the highlighted
step only, fed at 8% from the thickener/chest and controlled to 3.0%.
This boundary is stated explicitly on the page so the numbers never appear
to contradict the diagram.

### 7.2 Assumptions (printed as a numbered list on the page)
1. Perfect mixing in the chest: one consistency, C, everywhere; the outlet
   consistency equals the chest consistency.
2. Dilution water contains no fibre (0% consistency).
3. Density is constant, so volume and mass balances can be written with
   volumetric flows.
4. The chest level is free to change: volume changes whenever total inflow
   differs from outflow. Outflow is set by the downstream demand control
   (a simple level-independent draw in the base model; see §7.4).
5. The sensor measures the true consistency only after a dead time θ and
   adds random noise of size σ. The controller sees only the measurement.
6. The valve is linear and instant compared with the chest: valve % maps
   directly to water flow between its limits. (Valve faults are explored
   in the quiz, not the base model.)
7. Temperature, fibre quality, and chemistry do not change during a run.

### 7.3 Dynamic equations (the core of the model)
Words first: *"The level rises when more flows in than out. The
consistency moves toward the consistency of what is flowing in, at a speed
set by how much stock is already in the chest."*

Total balance (level/volume):
```
dV/dt = F_s + F_w − F_out
```

Fibre balance (consistency), perfect mixing:
```
d(V·C)/dt = F_s·C_in − F_out·C
```
Expanded on the page (product rule, one line of working shown) into the
form the code integrates:
```
dC/dt = [ F_s·(C_in − C) − F_w·C ] / V
```
Teaching points drawn out explicitly:
- Water appears only as −F_w·C: adding water cannot add fibre, it can only
  dilute what is there. This is why the process gain is *negative* — more
  water, lower consistency — and why the controller must be reverse-acting
  (explained in plain words).
- V is in the denominator: a fuller chest responds more slowly. This is
  the direct, visible consequence of allowing the level to change, and the
  simulator's level plot exists to make this point.
- At steady state both derivatives are zero, which recovers the dilution
  equation in §7.1 — the page shows this check so beginners see the dynamic
  and steady-state models agree.

Measurement model:
```
C_meas(t) = C(t − θ) + noise(σ)
```

### 7.4 Level handling — keeping it simple, as requested
- The chest level is *shown* and *affects the dynamics* (through V), but
  level control itself is out of scope: outflow is a fixed demand
  (F_out = F_s,initial + F_w,initial at the starting steady state) with an
  optional "downstream demand change" disturbance button that steps F_out.
- If V reaches V_min or V_max the simulation flags it in red
  ("chest nearly empty — response becomes very fast and the pump would
  cavitate" / "chest nearly full — overflow risk") and clamps V. This is a
  teaching moment, and it is also quiz material (Section 10, Q5).

### 7.5 Controller equations
Error: `e(t) = C_sp − C_meas(t)`. Because the process gain is negative,
the controller is presented in the form the code uses, with the sign
explained in words ("consistency too high → error negative → we need
*more* water, so the water command must rise when error falls"):

```
F_w(t) = F_w,bias + Kc · [ −e(t)  − (1/Ti)·∫e dt  +  Td · d(−e)/dt ]
```
Implemented and explained equivalently as a standard PID acting on the
*negative* error, with these safeguards, each explained in one sentence:
- **Integral anti-windup:** integration stops (clamping) while the valve
  is saturated — otherwise the controller "winds up" and overshoots badly
  when the valve finally moves. Demonstrated by the saturation scenario.
- **Derivative on measurement, not on error:** a setpoint step would
  otherwise cause a derivative "kick". Derivative uses C_meas.
- **Derivative filtering / noise warning:** with noise σ high, derivative
  action amplifies the noise; the page says so and the simulator proves it.
- Mode switching: P uses Kc only; PI adds Ti; PID adds Td. Sliders for
  inactive terms are hidden (conditional sliders), as on the improved
  BODE site.

Default tuning (to be validated in build testing, §12): Kc = 120
(L/min per % point), Ti = 4 min, Td = 0.3 min — chosen to give a clear,
slightly underdamped but stable response to the default disturbance, so
the default view already teaches something.

---

## 8. Section spec — Interactive simulator

### 8.1 Layout
Controls on the left / above, plots on the right / below (stacked on
mobile). A **Reset to steady start** button always returns to the §7.1
starting condition. Simulation length 60 min of process time, integration
step 0.05 min (Euler; stability checked in testing, §12).

### 8.2 Mode 1 — Manual (first, deliberately)
- One slider: water valve, 0–100%.
- The visitor tries to hold 3.0% after a disturbance button is pressed.
- Purpose stated on the page: *"Feel how long you wait between moving the
  valve and seeing the sensor move. That wait is dead time plus mixing —
  it is why automatic control of this loop is not trivial."*

### 8.3 Mode 2 — Automatic P / PI / PID
Controls (final list):

| Group | Control | Range / options | Default |
|---|---|---|---|
| Mode | Controller type | Proportional only / Proportional + Integral / Proportional + Integral + Derivative | PI |
| Setpoint | C_sp slider | 2.5–3.5% | 3.0% |
| Tuning | Kc slider | 10–400 L/min per % | 120 |
| Tuning | Ti slider (PI/PID only) | 0.5–20 min | 4 |
| Tuning | Td slider (PID only) | 0–2 min | 0.3 |
| Disturbance | Incoming consistency C_in | step buttons: Bad bale 8→10%, Clean batch 8→6.5%, plus slider 6–10% | 8% |
| Disturbance | Stock flow F_s | slider 80–120 L/min | 100 |
| Disturbance | Downstream demand | step button ±15% on F_out | off |
| Process | Dead time θ | 0–2.0 min | 0.5 |
| Process | Noise σ | 0–0.15 % points | 0.03 |
| Process | Initial chest volume V | 1,200–3,000 L | 2,000 |

Valve: 0–100% ↔ F_w 0–350 L/min, linear. Saturation is shown on the valve
plot (flat-topped trace + "valve saturated" flag) whenever it occurs.

### 8.4 Preset scenario buttons (one click sets everything)
1. **Setpoint change:** 3.0% → 3.3% at t = 5 min. Teaches tracking,
   overshoot, and derivative kick (compare P/PI/PID).
2. **Bad bale disturbance:** C_in 8% → 10% at t = 5 min. Teaches
   disturbance rejection and why P-only leaves an offset.
3. **Too-aggressive tuning:** Kc tripled, Ti halved. Teaches oscillation
   from over-tuning, worse with dead time.
4. **Noisy sensor + derivative:** σ at maximum, PID mode. Teaches why
   derivative is rarely used on noisy consistency measurements in mills.

### 8.5 Guardrails
- All sliders bounded to the ranges above; the simulation cannot produce
  negative flows, negative volume, or consistency outside 0–15%.
- Every preset has a one-line "What to look for" caption.

---

## 9. Section spec — Results

### 9.1 Plots (three, aligned time axes, units on all axes)
1. **Consistency vs time:** true consistency C (teal), measured
   consistency C_meas (thin grey, so noise and delay are visible), setpoint
   (amber dashed), ±0.1% tolerance band shaded.
2. **Water flow and valve vs time:** F_w (blue) with valve saturation
   flagged.
3. **Chest level / volume vs time:** V (slate) with V_min/V_max lines —
   included specifically so the changing-level effect is visible, not
   just asserted.

### 9.2 Performance measures — computed live, each defined in plain words
| Measure | Plain definition printed on the page | Technical definition used in code |
|---|---|---|
| Overshoot | "How far past the setpoint the consistency went, as a percentage of the change that was asked for." | (peak − final setpoint) / step size × 100%, signed by direction; reported for the consistency response after the event at t = 5 min |
| Settling time | "How long until the consistency gets close to the setpoint and stays there." | First time after which C stays within ±2% of the step size (±0.1% band fallback for disturbance runs) for the rest of the run; "did not settle" if never |
| Steady-state error | "The gap that remains between the consistency and the setpoint once everything has calmed down." | Mean of (C_sp − C) over the final 10 min of the run |
| (Optional, labelled "advanced") Integral of absolute error | "One number for total time spent away from setpoint — lower is better." | ∫|e| dt over the run |

### 9.3 Interpretation box (updates with the results)
Three short templated paragraphs, generated from the actual numbers, e.g.:
- "The consistency overshot the setpoint by X% because …" (cause selected
  by mode: P/PI/PID, saturation present or not, dead time high or not).
- "It settled in Y minutes. A fuller chest or a larger dead time would
  make this longer, because …"
- "The steady-state error is Z. With proportional-only control an offset
  is expected, because … With integral action it should approach zero
  unless the valve is saturated, because …"
Templated text is reviewed in testing so it can never state a cause that
contradicts the current settings (§12, check 6).

---

## 10. Tab 2 spec — Practice quiz: what can go wrong in a real mill

Format: 6 multiple-choice questions, full-word answers only (no
abbreviations anywhere — a stated lesson from the BODE site), immediate
feedback per question, a short explanation for every question whether the
visitor was right or wrong, and a "Try it in the simulator" pointer for
each. Final score shown at the end with a recap line.

| # | Real-mill scenario | Control concept tested | Correct idea |
|---|---|---|---|
| 1 | The consistency sensor slowly fouls with fibre and begins reading 0.4% lower than the true consistency. What does the controller do, and what happens to the real stock? | Measurement bias — the controller controls the *measurement*, not the truth | It believes the stock is too thin, cuts dilution water, and the true consistency drifts *above* setpoint while the display looks perfect. |
| 2 | A very thick bale sends incoming consistency so high that the water valve opens fully and stays at 100%, yet consistency is still above setpoint. What is this called, and what extra problem appears when the bale passes if integral action kept integrating? | Valve saturation and integral windup | Saturation; windup causes a large overshoot in the opposite direction unless anti-windup stops the integration while saturated. |
| 3 | Recycled bales vary load to load, so incoming consistency keeps stepping up and down. In the model, what is this variation? | Disturbance | It is a disturbance — a change the controller did not cause and cannot prevent, only react to through feedback. |
| 4 | A partially plugged sensor line doubles the time between a real change and the measurement. The previously well-tuned loop starts to oscillate. Why? | Increased dead time destabilises a loop tuned for less dead time | Added dead time adds phase lag/delay; the controller keeps acting on old information and over-corrects. Retune more gently (smaller gain, slower integral). |
| 5 | The stock chest runs nearly empty during a production surge. Why does the consistency loop suddenly become jumpy and hard to control? | Changing volume changes the time constant (gain/speed of the process) | Small V means the same water change alters consistency much faster; tuning chosen for a full chest is now too aggressive. |
| 6 | An engineer adds strong derivative action to a loop whose consistency measurement is noisy. The valve begins chattering rapidly. Why, and what is the usual mill practice? | Derivative amplifies measurement noise | Derivative responds to the *rate of change*, which noise makes enormous; mills typically use proportional + integral only, or heavily filtered derivative, on consistency loops. |

Question wording will be audited before publishing exactly as the BODE
quiz was: every option must be a complete, plausible statement (never a
meta-comment), the correct answer must follow from the definitions taught
on Tab 1, and no option may be identifiable by length or wording alone.

---

## 11. Tab 3 spec — Code ↔ Concepts

- All code from `pulp_consistency_app.py`, in the order it runs, split
  into numbered blocks. For each block a fixed four-part companion panel:
  1. **Concept** — the idea in one sentence.
  2. **Formula** — the equation from Tab 1 it implements, with symbols
     matched character-for-character to the code's variable names.
  3. **What each variable is** — name, meaning, units.
  4. **Try changing it** — one safe experiment (e.g., "double the dead
     time list length and watch the settling time").
- Planned block list: (1) imports and constants/defaults, (2) steady-state
  starting condition (the dilution equation), (3) volume balance
  integration, (4) consistency balance integration, (5) dead-time buffer
  and noise (measurement model), (6) error calculation, (7) proportional /
  integral / derivative terms with anti-windup and derivative-on-
  measurement, (8) valve saturation, (9) simulation loop and event
  (setpoint/disturbance) scheduling, (10) performance measures
  (overshoot, settling time, steady-state error, integral of absolute
  error), (11) plotting, (12) user-interface controls and presets.
- A mapping table at the top of the tab: concept (Tab 1 section) → formula
  → code block number, so a reader can jump in either direction.

---

## 12. Verification plan (before the site is called finished)

1. **Steady-state check:** with no event, the simulation holds 3.0%,
   F_w ≈ 166.7 L/min, and V constant for the full run.
2. **Hand calculation check:** one manual-mode valve step is compared
   against a hand-computed fibre balance for the first minutes.
3. **Direction check:** more water must always lower consistency; a
   positive disturbance in C_in must raise it. (Negative process gain.)
4. **Controller checks:** proportional-only leaves a visible offset after
   the bad-bale disturbance; proportional + integral removes it;
   proportional + integral + derivative with high noise shows visibly
   more valve movement than proportional + integral.
5. **Limits check:** no run in any preset produces negative flow, volume,
   or consistency, or consistency above 15%; saturation and chest-limit
   flags fire in the presets designed to trigger them.
6. **Text-vs-numbers check:** the interpretation box (§9.3) is read
   against the computed measures for every preset.
7. **Quiz audit:** every question and option re-read for logic,
   full words, and consistency with Tab 1 definitions (§10).
8. **Render check:** the published page is opened and every diagram,
   table, chart, and tab is confirmed to render; notation and units are
   checked on the page as published, not only in the source.
9. **Beginner check:** all terms in the glossaries are defined at first
   use; a read-through of Tab 1 top to bottom requires no outside
   knowledge.

---

## 13. Build sequence (after this plan is approved)

1. **Skeleton:** repository files, Marimo app with the three tabs, headings,
   table of contents, and professional styling. No model yet.
2. **Content:** beginner primers and the model section, with the variables
   and assumptions tables.
3. **Diagram:** mill flow diagram (SVG) with all nine snippets, trajectory
   strip, and the amber control loop; feedback-loop diagram.
4. **Model + simulator:** balances, measurement model, P/PI/PID controller
   with safeguards, manual mode, automatic mode, presets, guardrails.
5. **Results:** three plots, live performance measures, interpretation box.
6. **Practice tab:** six questions with feedback and simulator pointers.
7. **Code ↔ Concepts tab:** all blocks with companion panels and the
   mapping table.
8. **Verification:** the full Section 12 checklist, run on the published
   page.
9. **Publish:** push to the repository, confirm the GitHub Actions run
   succeeds, confirm the live URL loads, and report the live link.

Each stage is pushed to the repository as it completes, so progress is
visible and nothing exists only locally.

## 14. Out of scope (deliberately, to keep it simple)
- Level *control* (level is modelled and shown, not controlled).
- Nonlinear valve characteristics, valve stiction dynamics, and sensor
  dynamics beyond dead time + noise (these appear as quiz concepts only).
- Multiple interacting loops (for example basis-weight or moisture control
  on the paper machine).
- Any data from a real mill; all values are stated teaching values.

## 15. Open items for Sadie
None blocking. Two notes:
- The GitHub Pages workflow file may need to be added by Sadie as repo
  owner (same GitHub App limitation as the BODE repo) — instructions will
  be provided at the publish stage if so.
- If an instructor later specifies different tuning, flows, or chest size,
  only the defaults table (§7.1) changes; the structure of the site does
  not.
