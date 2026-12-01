"""Generate the professional SVG diagrams (mill diagram is a hero-style banner) for the Pulp Consistency Control site.

Run:  python make_assets.py
Palette (dark theme): charcoal-navy #0B1220 background, emerald green
#10B981 (process), turquoise #2DD4BF (control loop only), muted red for faults.
"""
import os

NAVY = "#0B1220"
INK = "#E2E8F0"
SLATE = "#94A3B8"
LIGHT = "#1E293B"
TEAL = "#10B981"
TEAL_DARK = "#34D399"
AMBER = "#2DD4BF"
RED = "#F87171"
WHITE = "#FFFFFF"

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
os.makedirs(ASSETS, exist_ok=True)


def esc(text):
    return text.replace("&", "&amp;")


def mill_flow_diagram():
    """Hero-style wide banner diagram: gradient navy-to-teal background,
    equipment glyphs, trajectory labels, turquoise control loop over Step 8."""
    steps = [
        ("1", "Recycled paper", "receiving", "dry bales"),
        ("2", "Hydrapulper", "tears bales apart", "14%"),
        ("3", "High-density", "cleaning", "heavy rejects out"),
        ("4", "Pressure", "screening", "5-6%"),
        ("5", "Low-density", "cleaning", "fine dirt out"),
        ("6", "Thickener /", "washer", "back up to ~8%"),
        ("7", "Blending /", "stock chest", "level changes"),
        ("8", "Dilution +", "consistency control", "CONTROLLED TO 3.0%"),
        ("9", "Machine chest +", "paper machine", "3.0% stock"),
    ]
    W, H = 1560, 600
    box_w, box_h, gap, x0, y0 = 150, 148, 16, 41, 268

    def glyph(i, cx, gy):
        """Simple equipment glyph centred at (cx, gy), drawn in emerald/light."""
        g = []
        if i == 0:  # bales: stacked blocks
            for k, (dx, dy) in enumerate([(-22, 6), (2, 6), (-10, -12)]):
                g.append(f'<rect x="{cx+dx}" y="{gy+dy}" width="22" height="16" rx="2" fill="none" stroke="{TEAL}" stroke-width="2"/>')
        elif i == 1:  # pulper: tank + rotor
            g.append(f'<path d="M {cx-24} {gy-14} L {cx+24} {gy-14} L {cx+17} {gy+16} L {cx-17} {gy+16} Z" fill="none" stroke="{TEAL}" stroke-width="2"/>')
            g.append(f'<circle cx="{cx}" cy="{gy+4}" r="7" fill="none" stroke="{INK}" stroke-width="2"/>')
            g.append(f'<line x1="{cx}" y1="{gy-14}" x2="{cx}" y2="{gy-3}" stroke="{INK}" stroke-width="2"/>')
        elif i in (2, 4):  # cyclone: cone + inlet (smaller for step 5)
            s = 1.0 if i == 2 else 0.8
            g.append(f'<path d="M {cx-16*s} {gy-12} L {cx+16*s} {gy-12} L {cx+3} {gy+16} L {cx-3} {gy+16} Z" fill="none" stroke="{TEAL}" stroke-width="2"/>')
            g.append(f'<rect x="{cx-16*s}" y="{gy-18}" width="{32*s}" height="7" fill="none" stroke="{TEAL}" stroke-width="2"/>')
        elif i == 3:  # screen: basket with slots
            g.append(f'<rect x="{cx-20}" y="{gy-15}" width="40" height="32" rx="3" fill="none" stroke="{TEAL}" stroke-width="2"/>')
            for dx in (-12, -4, 4, 12):
                g.append(f'<line x1="{cx+dx}" y1="{gy-9}" x2="{cx+dx}" y2="{gy+11}" stroke="{INK}" stroke-width="2"/>')
        elif i == 5:  # thickener drum
            g.append(f'<circle cx="{cx}" cy="{gy}" r="17" fill="none" stroke="{TEAL}" stroke-width="2.5"/>')
            g.append(f'<circle cx="{cx}" cy="{gy}" r="6" fill="none" stroke="{INK}" stroke-width="2"/>')
        elif i == 6:  # chest with agitator
            g.append(f'<rect x="{cx-20}" y="{gy-15}" width="40" height="32" rx="3" fill="none" stroke="{TEAL}" stroke-width="2"/>')
            g.append(f'<line x1="{cx}" y1="{gy-15}" x2="{cx}" y2="{gy+10}" stroke="{INK}" stroke-width="2"/>')
            g.append(f'<line x1="{cx-9}" y1="{gy+10}" x2="{cx+9}" y2="{gy+10}" stroke="{INK}" stroke-width="2.5"/>')
        elif i == 7:  # control step: valve bowtie (amber) + sensor circle
            g.append(f'<polygon points="{cx-20},{gy-10} {cx-20},{gy+10} {cx},{gy}" fill="{AMBER}"/>')
            g.append(f'<polygon points="{cx+20},{gy-10} {cx+20},{gy+10} {cx},{gy}" fill="{AMBER}"/>')
            g.append(f'<circle cx="{cx+26}" cy="{gy-14}" r="9" fill="none" stroke="{AMBER}" stroke-width="2"/>')
            g.append(f'<text x="{cx+26}" y="{gy-10}" text-anchor="middle" font-size="10" font-weight="bold" fill="{AMBER}">S</text>')
        else:  # paper machine: frame + rolls
            g.append(f'<rect x="{cx-24}" y="{gy-13}" width="48" height="28" rx="3" fill="none" stroke="{TEAL}" stroke-width="2"/>')
            for dx in (-14, 0, 14):
                g.append(f'<circle cx="{cx+dx}" cy="{gy+1}" r="6" fill="none" stroke="{INK}" stroke-width="1.8"/>')
        return g

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">',
        "<defs>"
        f'<linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{NAVY}"/><stop offset="0.55" stop-color="#0C2B26"/>'
        f'<stop offset="1" stop-color="{TEAL}"/></linearGradient>'
        f'<linearGradient id="amberGrad" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{AMBER}"/><stop offset="1" stop-color="#22D3EE"/></linearGradient>'
        "</defs>",
        f'<rect width="{W}" height="{H}" fill="url(#bgGrad)"/>',
        f'<circle cx="{W-140}" cy="40" r="150" fill="#FFFFFF" opacity="0.05"/>',
        f'<circle cx="90" cy="{H-30}" r="120" fill="#FFFFFF" opacity="0.04"/>',
        f'<text x="41" y="52" font-size="15" font-weight="bold" letter-spacing="3" fill="#2DD4BF">RECYCLED PAPER MILL &#183; PROCESS DYNAMICS &amp; CONTROL</text>',
        f'<text x="41" y="94" font-size="34" font-weight="bold" fill="{WHITE}">Pulp Consistency Control &#8212; Mill Flow Diagram</text>',
        f'<text x="41" y="122" font-size="16" fill="#CBD5E1">From bales at the pulper to paper at the machine: nine steps that take stock from about 14% consistency to a controlled 3.0%.</text>',
    ]
    # trajectory strip (translucent white on gradient)
    parts.append(f'<rect x="41" y="146" width="{W-82}" height="40" rx="8" fill="#FFFFFF" opacity="0.12"/>')
    parts.append(
        f'<text x="61" y="172" font-size="16" font-weight="bold" fill="{WHITE}">'
        "Consistency trajectory: 14% pulper &#8594; 5-6% screening &#8594; 8% after thickener &#8594; "
        f'<tspan fill="#2DD4BF">3.0% controlled at Step 8</tspan> &#8594; paper machine</text>'
    )
    # amber control loop drawn over step 8
    x8 = x0 + 7 * (box_w + gap)
    cx8 = x8 + box_w // 2
    ly = 214  # loop baseline above the boxes
    parts.append(f'<rect x="{cx8-118}" y="{ly-26}" width="86" height="30" rx="6" fill="url(#amberGrad)"/>')
    parts.append(f'<text x="{cx8-75}" y="{ly-6}" text-anchor="middle" font-size="12.5" font-weight="bold" fill="{WHITE}">CONTROLLER</text>')
    parts.append(f'<circle cx="{cx8+92}" cy="{ly-11}" r="15" fill="none" stroke="#2DD4BF" stroke-width="2.5"/>')
    parts.append(f'<text x="{cx8+92}" y="{ly-6}" text-anchor="middle" font-size="12" font-weight="bold" fill="#2DD4BF">S</text>')
    parts.append(f'<text x="{cx8+92}" y="{ly+18}" text-anchor="middle" font-size="10.5" fill="#99F6E4">SENSOR</text>')
    parts.append(f'<polygon points="{cx8-8},{ly-21} {cx8-8},{ly-1} {cx8+8},{ly-11}" fill="#2DD4BF"/>')
    parts.append(f'<polygon points="{cx8+24},{ly-21} {cx8+24},{ly-1} {cx8+8},{ly-11}" fill="#2DD4BF"/>')
    parts.append(f'<text x="{cx8+8}" y="{ly+18}" text-anchor="middle" font-size="10.5" fill="#99F6E4">VALVE</text>')
    parts.append(f'<line x1="{cx8-32}" y1="{ly-11}" x2="{cx8-10}" y2="{ly-11}" stroke="#2DD4BF" stroke-width="2.5"/>')
    parts.append(f'<line x1="{cx8+26}" y1="{ly-11}" x2="{cx8+75}" y2="{ly-11}" stroke="#2DD4BF" stroke-width="2.5" stroke-dasharray="5 3"/>')
    parts.append(f'<text x="{cx8-118}" y="{ly+18}" font-size="10.5" fill="#99F6E4">SETPOINT 3.0%</text>')
    parts.append(f'<line x1="{cx8+8}" y1="{ly+22}" x2="{cx8+8}" y2="{y0-4}" stroke="#2DD4BF" stroke-width="2.5"/>')
    parts.append(f'<polygon points="{cx8+3},{y0-6} {cx8+8},{y0+3} {cx8+13},{y0-6}" fill="#2DD4BF"/>')
    parts.append(f'<line x1="{cx8+92}" y1="{ly+22}" x2="{cx8+92}" y2="{y0-4}" stroke="#2DD4BF" stroke-width="2" stroke-dasharray="5 3"/>')
    # equipment boxes
    for i, (num, line1, line2, note) in enumerate(steps):
        x = x0 + i * (box_w + gap)
        highlighted = i == 7
        stroke = AMBER if highlighted else TEAL
        sw = 4 if highlighted else 2
        fill = "#134E4A" if highlighted else "#1E293B"
        parts.append(f'<rect x="{x}" y="{y0}" width="{box_w}" height="{box_h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        parts.append(f'<circle cx="{x+19}" cy="{y0+19}" r="11" fill="{stroke}"/>')
        parts.append(f'<text x="{x+19}" y="{y0+24}" text-anchor="middle" font-size="12" font-weight="bold" fill="{WHITE}">{num}</text>')
        parts += glyph(i, x + box_w // 2, y0 + 52)
        parts.append(f'<text x="{x+box_w//2}" y="{y0+102}" text-anchor="middle" font-size="13.5" font-weight="bold" fill="{INK}">{esc(line1)}</text>')
        parts.append(f'<text x="{x+box_w//2}" y="{y0+120}" text-anchor="middle" font-size="13.5" font-weight="bold" fill="{INK}">{esc(line2)}</text>')
        parts.append(f'<text x="{x+box_w//2}" y="{y0+139}" text-anchor="middle" font-size="10.5" font-weight="{"bold" if highlighted else "normal"}" fill="{AMBER if highlighted else SLATE}">{esc(note)}</text>')
        if i < len(steps) - 1:
            ax = x + box_w + 2
            ay = y0 + box_h // 2
            parts.append(f'<line x1="{ax}" y1="{ay}" x2="{ax+gap-4}" y2="{ay}" stroke="{WHITE}" stroke-width="2.5"/>')
            parts.append(f'<polygon points="{ax+gap-4},{ay-5} {ax+gap+3},{ay} {ax+gap-4},{ay+5}" fill="{WHITE}"/>')
    y1 = y0 + box_h + 42
    parts.append(f'<text x="41" y="{y1}" font-size="16" fill="{WHITE}">Everything before Step 8 creates variability. <tspan font-weight="bold" fill="#2DD4BF">Step 8 is where control fights it.</tspan></text>')
    parts.append(f'<text x="41" y="{y1+26}" font-size="13" fill="#CBD5E1">Turquoise is used only for the control loop: the consistency sensor, the controller, and the dilution-water valve. Faults explored in the Practice tab: sensor fouling, valve saturation, plugged sensor lines, low chest level, noisy measurements.</text>')
    parts.append("</svg>")
    return "\n".join(parts)

def control_loop_diagram():
    W, H = 900, 360
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">',
        f'<rect width="{W}" height="{H}" fill="#0F172A"/>',
        f'<text x="24" y="36" font-size="22" font-weight="bold" fill="{INK}">Feedback Control Loop — Consistency Control</text>',
        f'<text x="24" y="60" font-size="13.5" fill="{SLATE}">Measure, compare with the setpoint, adjust the water valve, measure again. The cycle never stops.</text>',
    ]

    def box(x, y, w, h, title, sub, stroke, fill):
        return [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>',
            f'<text x="{x+w//2}" y="{y+34}" text-anchor="middle" font-size="15" font-weight="bold" fill="{INK}">{title}</text>',
            f'<text x="{x+w//2}" y="{y+56}" text-anchor="middle" font-size="12" fill="{SLATE}">{sub}</text>',
        ]

    def arrow(x1, y1, x2, y2, colour=INK):
        return [
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{colour}" stroke-width="2.5"/>',
            f'<polygon points="{x2-6},{y2-5} {x2+1},{y2} {x2-6},{y2+5}" fill="{colour}"/>',
        ]

    # setpoint -> controller -> valve -> process -> sensor -> back
    parts += box(40, 110, 170, 74, "SETPOINT", "3.0% consistency", AMBER, "#0E2A30")
    parts += box(290, 110, 180, 74, "CONTROLLER", "compares, decides", AMBER, "#0E2A30")
    parts += box(550, 110, 160, 74, "WATER VALVE", "dilution water flow", AMBER, "#0E2A30")
    parts += box(550, 240, 300, 74, "CHEST + MIXING POINT", "stock diluted toward 3.0%", TEAL, "#0B2420")
    parts += box(40, 240, 300, 74, "CONSISTENCY SENSOR", "measures the mixed stock", TEAL, "#0B2420")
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
