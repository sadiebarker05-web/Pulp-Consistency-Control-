"""Generate the professional SVG diagrams for the Pulp Consistency Control site.

Run:  python make_assets.py
Palette: navy #1B2A4A, slate, teal #0F766E, amber #D97706 (control only),
muted red for faults. Professional palette only.
"""
import os

NAVY = "#1B2A4A"
SLATE = "#64748B"
LIGHT = "#F1F5F9"
TEAL = "#0F766E"
TEAL_DARK = "#115E59"
AMBER = "#D97706"
RED = "#B91C1C"
WHITE = "#FFFFFF"

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
os.makedirs(ASSETS, exist_ok=True)


def esc(text):
    return text.replace("&", "&amp;")


def mill_flow_diagram():
    steps = [
        ("1", "Recycled paper", "receiving", "~14% at pulper"),
        ("2", "Hydrapulper", "tears bales apart", "14%"),
        ("3", "High-density", "cleaning", "heavy rejects out"),
        ("4", "Pressure", "screening", "5-6%"),
        ("5", "Low-density", "cleaning", "fine dirt out"),
        ("6", "Thickener /", "washer", "back up to ~8%"),
        ("7", "Blending /", "stock chest", "level changes"),
        ("8", "Dilution +", "consistency control", "CONTROLLED TO 3.0%"),
        ("9", "Machine chest +", "paper machine", "3.0% stock"),
    ]
    W, H = 1440, 430
    box_w, box_h, gap, x0, y0 = 138, 110, 20, 24, 150
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">',
        f'<rect width="{W}" height="{H}" fill="{WHITE}"/>',
        f'<text x="24" y="36" font-size="24" font-weight="bold" fill="{NAVY}">Recycled Paper Mill — Flow Diagram</text>',
        f'<text x="24" y="62" font-size="14" fill="{SLATE}">Consistency trajectory: about 14% at the pulper, diluted through the process, controlled to 3.0% at the paper machine.</text>',
    ]
    # trajectory strip
    parts.append(f'<rect x="24" y="82" width="{W-48}" height="34" rx="6" fill="{LIGHT}"/>')
    parts.append(
        f'<text x="40" y="104" font-size="14" font-weight="bold" fill="{TEAL_DARK}">'
        "14% pulper &#8594; 5-6% screening &#8594; 8% after thickener &#8594; "
        f'<tspan fill="{AMBER}">3.0% controlled (Step 8)</tspan> &#8594; paper machine</text>'
    )
    # amber control loop above step 8
    x8 = x0 + 7 * (box_w + gap)
    cx = x8 + box_w // 2
    parts.append(f'<rect x="{x8-6}" y="128" width="{box_w+12}" height="30" rx="6" fill="none" stroke="{AMBER}" stroke-width="2"/>')
    parts.append(f'<text x="{cx}" y="148" text-anchor="middle" font-size="12" font-weight="bold" fill="{AMBER}">SENSOR &#8594; CONTROLLER &#8594; VALVE</text>')
    parts.append(f'<line x1="{cx}" y1="158" x2="{cx}" y2="{y0}" stroke="{AMBER}" stroke-width="2" stroke-dasharray="4 3"/>')
    for i, (num, line1, line2, note) in enumerate(steps):
        x = x0 + i * (box_w + gap)
        highlighted = i == 7
        stroke = AMBER if highlighted else TEAL
        sw = 3.5 if highlighted else 2
        fill = "#FFFBEB" if highlighted else "#F0FDF9"
        parts.append(f'<rect x="{x}" y="{y0}" width="{box_w}" height="{box_h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        parts.append(f'<circle cx="{x+18}" cy="{y0+20}" r="11" fill="{stroke}"/>')
        parts.append(f'<text x="{x+18}" y="{y0+25}" text-anchor="middle" font-size="12" font-weight="bold" fill="{WHITE}">{num}</text>')
        parts.append(f'<text x="{x+box_w//2}" y="{y0+52}" text-anchor="middle" font-size="13.5" font-weight="bold" fill="{NAVY}">{esc(line1)}</text>')
        parts.append(f'<text x="{x+box_w//2}" y="{y0+71}" text-anchor="middle" font-size="13.5" font-weight="bold" fill="{NAVY}">{esc(line2)}</text>')
        parts.append(f'<text x="{x+box_w//2}" y="{y0+94}" text-anchor="middle" font-size="11" fill="{SLATE}">{esc(note)}</text>')
        if i < len(steps) - 1:
            ax = x + box_w + 3
            ay = y0 + box_h // 2
            parts.append(f'<line x1="{ax}" y1="{ay}" x2="{ax+gap-6}" y2="{ay}" stroke="{NAVY}" stroke-width="2.5"/>')
            parts.append(f'<polygon points="{ax+gap-6},{ay-5} {ax+gap+1},{ay} {ax+gap-6},{ay+5}" fill="{NAVY}"/>')
    y1 = y0 + box_h + 34
    parts.append(f'<text x="24" y="{y1}" font-size="13.5" fill="{NAVY}">Everything before Step 8 creates variability. <tspan font-weight="bold">Step 8 is where control fights it.</tspan></text>')
    parts.append(f'<text x="24" y="{y1+24}" font-size="12.5" fill="{SLATE}">Amber is used only for the control loop: the consistency sensor, the controller, and the dilution-water valve.</text>')
    parts.append(f'<text x="24" y="{y1+46}" font-size="12.5" fill="{RED}">Faults explored in the Practice tab: sensor fouling, valve saturation, plugged sensor lines, low chest level, noisy measurements.</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def control_loop_diagram():
    W, H = 900, 360
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">',
        f'<rect width="{W}" height="{H}" fill="{WHITE}"/>',
        f'<text x="24" y="36" font-size="22" font-weight="bold" fill="{NAVY}">Feedback Control Loop — Consistency Control</text>',
        f'<text x="24" y="60" font-size="13.5" fill="{SLATE}">Measure, compare with the setpoint, adjust the water valve, measure again. The cycle never stops.</text>',
    ]

    def box(x, y, w, h, title, sub, stroke, fill):
        return [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>',
            f'<text x="{x+w//2}" y="{y+34}" text-anchor="middle" font-size="15" font-weight="bold" fill="{NAVY}">{title}</text>',
            f'<text x="{x+w//2}" y="{y+56}" text-anchor="middle" font-size="12" fill="{SLATE}">{sub}</text>',
        ]

    def arrow(x1, y1, x2, y2, colour=NAVY):
        return [
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{colour}" stroke-width="2.5"/>',
            f'<polygon points="{x2-6},{y2-5} {x2+1},{y2} {x2-6},{y2+5}" fill="{colour}"/>',
        ]

    # setpoint -> controller -> valve -> process -> sensor -> back
    parts += box(40, 110, 170, 74, "SETPOINT", "3.0% consistency", AMBER, "#FFFBEB")
    parts += box(290, 110, 180, 74, "CONTROLLER", "compares, decides", AMBER, "#FFFBEB")
    parts += box(550, 110, 160, 74, "WATER VALVE", "dilution water flow", AMBER, "#FFFBEB")
    parts += box(550, 240, 300, 74, "CHEST + MIXING POINT", "stock diluted toward 3.0%", TEAL, "#F0FDF9")
    parts += box(40, 240, 300, 74, "CONSISTENCY SENSOR", "measures the mixed stock", TEAL, "#F0FDF9")
    parts += arrow(210, 147, 284, 147, AMBER)
    parts += arrow(470, 147, 544, 147, AMBER)
    # valve down to process
    parts.append(f'<line x1="630" y1="184" x2="630" y2="234" stroke="{TEAL}" stroke-width="2.5"/>')
    parts.append(f'<polygon points="625,234 630,241 635,234" fill="{TEAL}"/>')
    # process left to sensor
    parts.append(f'<line x1="550" y1="277" x2="346" y2="277" stroke="{TEAL}" stroke-width="2.5"/>')
    parts.append(f'<polygon points="346,272 339,277 346,282" fill="{TEAL}"/>')
    # sensor up to controller (feedback path, amber dashed)
    parts.append(f'<line x1="190" y1="240" x2="190" y2="196" stroke="{AMBER}" stroke-width="2.5" stroke-dasharray="5 3"/>')
    parts.append(f'<line x1="190" y1="196" x2="370" y2="196" stroke="{AMBER}" stroke-width="2.5" stroke-dasharray="5 3"/>')
    parts.append(f'<line x1="370" y1="196" x2="370" y2="190" stroke="{AMBER}" stroke-width="2.5" stroke-dasharray="5 3"/>')
    parts.append(f'<polygon points="365,190 370,183 375,190" fill="{AMBER}"/>')
    parts.append(f'<text x="280" y="188" text-anchor="middle" font-size="12" font-weight="bold" fill="{AMBER}">FEEDBACK: measured consistency</text>')
    parts.append(f'<text x="745" y="100" font-size="12.5" fill="{RED}">Disturbances enter here:</text>')
    parts.append(f'<text x="745" y="118" font-size="12.5" fill="{RED}">bad bales, flow changes</text>')
    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    with open(os.path.join(ASSETS, "mill_flow_diagram.svg"), "w") as f:
        f.write(mill_flow_diagram())
    with open(os.path.join(ASSETS, "control_loop_diagram.svg"), "w") as f:
        f.write(control_loop_diagram())
    print("Wrote assets/mill_flow_diagram.svg and assets/control_loop_diagram.svg")
