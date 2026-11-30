# Pulp Consistency Control — Recycled Paper Mill

An interactive teaching website about **process dynamics and feedback control**,
built around one real example: controlling the consistency of recycled pulp by
adjusting dilution-water flow.

The site assumes no prior knowledge. It explains what consistency is, walks
through a recycled fibre line step by step (about 14% consistency at the
pulper, diluted and controlled to **3.0%** at the paper machine), builds a
simple perfect-mixing model with a changing chest level, and then lets visitors
run the loop themselves — first in manual mode, then with a proportional /
proportional + integral / proportional + integral + derivative controller they
tune themselves.

## Tabs

1. **Learn & Simulate** — primers, the detailed mill flow diagram, the model
   (balances, assumptions, equations), the interactive simulator, live results
   (overshoot, settling time, steady-state error), and a summary.
2. **Practice: What Can Go Wrong** — a six-question quiz about real mill
   failures, each one framed as a control-systems problem (sensor fouling,
   valve saturation and integral windup, disturbances, dead time, changing
   chest level, derivative action on a noisy measurement).
3. **Code ↔ Concepts** — the simulation code, block by block, matched to the
   concepts and formulas it implements.

## Run it locally

```bash
pip install -r requirements.txt
marimo run pulp_consistency_app.py
```

## Live site

**https://sadiebarker05-web.github.io/Pulp-Consistency-Control-/**
(placeholder until the GitHub Pages workflow in `PAGES_SETUP.md` has run
successfully for the first time)

## Files

| File | Purpose |
|---|---|
| `pulp_consistency_app.py` | The Marimo application (all three tabs) |
| `BUILD_PLAN.md` | The full build plan this site was built from |
| `make_assets.py` | Generates the SVG diagrams in `assets/` |
| `assets/` | `mill_flow_diagram.svg`, `control_loop_diagram.svg` |
| `requirements.txt` | Python dependencies |
| `pages.yml.txt` + `PAGES_SETUP.md` | One-time GitHub Pages setup |

## Model in one paragraph

Thick stock at about 8% consistency flows from the stock chest at 100 litres
per minute; dilution water (the manipulated variable) brings it to the 3.0%
setpoint — about 166.7 litres per minute of water at steady state. The chest
is perfectly mixed and its level is free to change, so the dynamics are
dV/dt = Fs + Fw − Fout and dC/dt = [Fs(Cin − C) − Fw·C] / V, with the sensor
reporting a delayed, noisy measurement to a P / PI / PID controller with
anti-windup.
