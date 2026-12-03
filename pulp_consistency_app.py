import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium", app_title="Pulp Consistency Control — Recycled Paper Mill")


@app.cell(hide_code=True)
def _():
    import marimo as mo
    import numpy as np
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Dark theme palette: charcoal-navy surfaces, emerald green = process,
    # cyan = control loop / valve, warm amber = setpoint / target,
    # muted red = faults only:
    NAVY = "#E2E8F0"
    SLATE = "#94A3B8"
    TEAL = "#22C55E"
    AMBER = "#F59E0B"
    BLUE = "#22D3EE"
    RED = "#F87171"
    GREY = "#9CA3AF"
    LIGHT = "#1E293B"

    plt.rcParams.update(
        {
            "axes.facecolor": "#0F172A",
            "figure.facecolor": "#0F172A",
            "axes.edgecolor": SLATE,
            "axes.labelcolor": NAVY,
            "xtick.color": NAVY,
            "ytick.color": NAVY,
            "text.color": NAVY,
            "axes.grid": True,
            "grid.color": "#334155",
            "grid.linewidth": 0.7,
        }
    )
    return AMBER, BLUE, GREY, LIGHT, NAVY, RED, SLATE, TEAL, mo, np, plt


@app.cell(hide_code=True)
def _(mo):
    # Dark-mode support: Marimo's own chrome cannot be fully themed from inside
    # a notebook, but the page background and prose/markdown text can. Every
    # rule below sets background AND colour together on the containers it
    # targets, and uses no !important on inline-styled elements' properties,
    # so the app's own inline-styled cards/banners keep their exact colours.
    mo.Html(
        "<style>"
        # Marimo's whole UI (page, tab bar, cards, widgets) is painted from
        # these CSS variables, so overriding the variables themselves is
        # what actually turns the page dark. Setting colours on body/main
        # alone (the previous attempt) lightened the text while Marimo's
        # variable-driven containers stayed white, making prose invisible.
        ":root{color-scheme:dark !important;"
        "--background:#0B1220 !important;"
        "--foreground:#E2E8F0 !important;"
        "--card:#1E293B !important;"
        "--card-foreground:#E2E8F0 !important;"
        "--popover:#1E293B !important;"
        "--popover-foreground:#E2E8F0 !important;"
        "--muted:#1E293B !important;"
        "--muted-foreground:#94A3B8 !important;"
        "--border:#334155 !important;"
        "--input:#334155 !important;"
        "--primary:#22C55E !important;"
        "--primary-foreground:#0B1220 !important;"
        "--secondary:#1E293B !important;"
        "--secondary-foreground:#E2E8F0 !important;"
        "--accent:#134E4A !important;"
        "--accent-foreground:#2DD4BF !important;"
        "--ring:#2DD4BF !important}"
        "html,body{background-color:#0B1220 !important;color:#E2E8F0 !important}"
        ".prose,.markdown{color:#E2E8F0 !important}"
        "h1,h2,h3,h4,h5,h6{color:#F8FAFC !important}"
        "p,li,td,th,label,span{color:#E2E8F0}"
        # Markdown tables: Marimo stripes odd rows with a pale lime
        # variable (--lime-2) and bold prose uses --tw-prose-bold, so the
        # exact selectors/variables Marimo uses are overridden here.
        "table{background-color:#0F172A !important}"
        "thead th{background-color:#1E293B !important;color:#F8FAFC !important}"
        "tbody td{color:#E2E8F0 !important}"
        ".markdown table tbody tr:nth-child(odd){background-color:#0F172A !important}"
        ".markdown table tbody tr:nth-child(even){background-color:#16233B !important}"
        ".markdown table tbody tr:hover{background-color:#1E293B !important}"
        ".prose{--tw-prose-body:#E2E8F0 !important;--tw-prose-bold:#F8FAFC !important;"
        "--tw-prose-headings:#F8FAFC !important;--tw-prose-links:#2DD4BF !important;"
        "--tw-prose-counters:#94A3B8 !important;--tw-prose-bullets:#94A3B8 !important;"
        "--tw-prose-hr:#334155 !important;--tw-prose-quotes:#E2E8F0 !important;"
        "--tw-prose-quote-borders:#22C55E !important;--tw-prose-captions:#94A3B8 !important;"
        "--tw-prose-code:#A7F3D0 !important;--tw-prose-pre-code:#E2E8F0 !important;"
        "--tw-prose-pre-bg:#1E293B !important;--tw-prose-th-borders:#334155 !important;"
        "--tw-prose-td-borders:#334155 !important}"
        # Bold/emphasised words in prose keep Marimo's dark colour unless
        # they are targeted directly (seen live: dark-on-dark fragments).
        "strong,b{color:#F8FAFC !important}"
        "em{color:#E2E8F0 !important}"
        # The tab bar is a Radix tab list; it does not follow the theme
        # variables, so style it by its stable ARIA roles instead.
        "[role=tablist]{background-color:#1E293B !important;border-color:#334155 !important}"
        "[role=tab]{color:#94A3B8 !important;background-color:transparent !important}"
        "[role=tab][data-state=active]{background-color:#0F172A !important;color:#2DD4BF !important}"
        "a{color:#2DD4BF}"
        "table,td,th{border-color:#334155 !important}"
        "code,pre{background-color:#1E293B !important;color:#A7F3D0 !important}"
        "input,select,textarea{background-color:#1E293B;color:#E2E8F0}"
        "</style>"
    )
    return


@app.cell(hide_code=True)
def _(np):
    DT = 0.05
    T_END = 60.0
    EVENT_T = 5.0
    V_MIN, V_MAX = 800.0, 3200.0
    FW_MAX = 350.0

    def simulate(mode, controller, valve_pct, Kc, Ti, Td, Csp, scenario,
                 Cin_base, Fs, theta, sigma, V0):
        """Simulate the dilution / consistency-control step (BUILD_PLAN section 7).

        Balances (perfect mixing, changing chest volume):
            dV/dt = Fs + Fw - Fout          (Fout fixed at the starting steady total)
            dC/dt = [Fs*(Cin - C) - Fw*C] / V
        Measurement: Cmeas(t) = C(t - theta) + noise(sigma), rng seed 42.
        Controller acts on u = -e = Cmeas - Csp (positive when the stock is
        too thick and needs more water), around the steady-state bias flow.
        """
        n = int(T_END / DT) + 1
        t = np.linspace(0, T_END, n)
        Fw_bias = Fs * (Cin_base - Csp) / Csp if Csp > 0 else 0.0
        Fout_base = Fs + Fw_bias
        rng = np.random.default_rng(42)
        noise = rng.normal(0.0, sigma, n) if sigma > 0 else np.zeros(n)
        delay = int(round(theta / DT))
        hist = [Csp] * (delay + 1)

        C_arr = np.zeros(n); Cm_arr = np.zeros(n); Fw_arr = np.zeros(n)
        V_arr = np.zeros(n); Csp_arr = np.zeros(n); Cin_arr = np.zeros(n)
        Fout_arr = np.zeros(n)
        C = Csp; V = V0
        int_u = 0.0; d_filt = 0.0; prev_meas = Csp
        saturated = False; chest_flag = ""
        alpha = DT / (0.1 + DT)  # derivative filter, time constant 0.1 min

        for i in range(n):
            ti = t[i]
            ev = ti >= EVENT_T - 1e-9
            Csp_t = Csp + 0.3 if (ev and scenario.startswith("Setpoint")) else Csp
            if ev and scenario.startswith("Bad bale"):
                Cin_t = 10.0
            elif ev and scenario.startswith("Clean batch"):
                Cin_t = 6.5
            else:
                Cin_t = Cin_base
            Fout_t = Fout_base * 1.15 if (ev and scenario.startswith("Downstream")) else Fout_base

            delayed = hist[0] if delay > 0 else C
            Cmeas = max(0.0, delayed + noise[i])

            if mode == "Manual":
                Fw = valve_pct / 100.0 * FW_MAX
            else:
                u = Cmeas - Csp_t  # = -e: positive when too thick, needs more water
                raw_d = (Cmeas - prev_meas) / DT
                d_filt += alpha * (raw_d - d_filt)
                use_i = controller != "Proportional only"
                use_d = controller == "Proportional + Integral + Derivative"
                int_trial = int_u + u * DT if use_i else int_u
                Fw_trial = (Fw_bias + Kc * u
                            + (Kc / Ti * int_trial if use_i else 0.0)
                            + (Kc * Td * d_filt if use_d else 0.0))
                # Anti-windup: do not accept the integral step while the valve
                # is saturated AND u would push it further into saturation.
                if not ((Fw_trial > FW_MAX and u > 0) or (Fw_trial < 0 and u < 0)):
                    int_u = int_trial
                Fw = (Fw_bias + Kc * u
                      + (Kc / Ti * int_u if use_i else 0.0)
                      + (Kc * Td * d_filt if use_d else 0.0))
            prev_meas = Cmeas
            Fw = float(np.clip(Fw, 0.0, FW_MAX))
            if Fw >= FW_MAX or Fw <= 0.0:
                saturated = True

            C_arr[i] = C; Cm_arr[i] = Cmeas; Fw_arr[i] = Fw; V_arr[i] = V
            Csp_arr[i] = Csp_t; Cin_arr[i] = Cin_t; Fout_arr[i] = Fout_t

            dV = Fs + Fw - Fout_t
            dC = (Fs * (Cin_t - C) - Fw * C) / V
            V_new = V + dV * DT
            if V_new <= V_MIN:
                V_new = V_MIN; chest_flag = "low"
            elif V_new >= V_MAX:
                V_new = V_MAX; chest_flag = "high"
            V = V_new
            C = float(np.clip(C + dC * DT, 0.0, 15.0))
            hist.append(C)
            if len(hist) > delay + 1:
                hist.pop(0)

        return dict(t=t, C=C_arr, Cmeas=Cm_arr, Fw=Fw_arr, V=V_arr, Csp=Csp_arr,
                    Cin=Cin_arr, Fout=Fout_arr, saturated=saturated,
                    chest_flag=chest_flag, Fw_bias=Fw_bias)

    def compute_metrics(res):
        """Overshoot, settling time, steady-state error, IAE (BUILD_PLAN 9.2)."""
        t, C, Csp = res["t"], res["C"], res["Csp"]
        dt = t[1] - t[0]
        iae = float(np.sum(np.abs(Csp - C)) * dt)
        sse = float(np.mean(Csp[-200:] - C[-200:]))  # final 10 minutes
        ev_idx = int(np.searchsorted(t, EVENT_T))
        Csp_final = Csp[-1]
        post = C[ev_idx:]
        viol = np.where(np.abs(post - Csp_final) > 0.1)[0]
        if len(viol) == 0:
            settling = 0.0
        elif viol[-1] >= len(post) - 1:
            settling = None  # did not settle within the run
        else:
            settling = float(t[ev_idx + viol[-1] + 1] - EVENT_T)
        step = Csp_final - Csp[0]
        if abs(step) > 1e-9:
            if step > 0:
                overshoot = max(0.0, (post.max() - Csp_final) / step * 100.0)
            else:
                overshoot = max(0.0, (Csp_final - post.min()) / abs(step) * 100.0)
        else:
            peak_dev = float(np.max(np.abs(post - Csp_final))) if len(post) else 0.0
            if peak_dev < 0.02:
                # Guard: with no setpoint step, a sub-0.02-point wiggle is
                # noise/ripple, not a real crossing of the setpoint.
                overshoot = 0.0
            else:
                direction = np.sign(post[np.argmax(np.abs(post - Csp_final))] - Csp_final)
                opp = -direction * (post - Csp_final)
                overshoot = float(max(0.0, opp.max()) / peak_dev * 100.0)
        return dict(iae=iae, sse=sse, settling=settling,
                    overshoot_pct=float(overshoot))

    return compute_metrics, simulate


@app.cell(hide_code=True)
def _(mo):
    # State for the seven simulator controls the preset buttons set.
    # These live in their own cells so that pressing a preset re-creates
    # only those seven widgets and never resets the quiz, the step
    # selector, or the other sliders.
    get_mode, set_mode = mo.state("Automatic")
    get_ctrl, set_ctrl = mo.state("Proportional + Integral")
    get_scen, set_scen = mo.state("Bad bale: incoming consistency 8% to 10% at 5 min")
    get_kc, set_kc = mo.state(120)
    get_ti, set_ti = mo.state(4.0)
    get_td, set_td = mo.state(0.3)
    get_theta, set_theta = mo.state(0.5)
    get_csp, set_csp = mo.state(3.0)
    get_cin, set_cin = mo.state(8.0)
    get_fs, set_fs = mo.state(100)
    get_sigma, set_sigma = mo.state(0.03)
    get_v0, set_v0 = mo.state(2000)
    return (
        get_cin, get_csp, get_ctrl, get_fs, get_kc, get_mode, get_scen,
        get_sigma, get_td, get_theta, get_ti, get_v0,
        set_cin, set_csp, set_ctrl, set_fs, set_kc, set_mode, set_scen,
        set_sigma, set_td, set_theta, set_ti, set_v0,
    )


@app.cell(hide_code=True)
def _(
    get_cin, get_csp, get_ctrl, get_fs, get_kc, get_mode, get_scen, get_sigma,
    get_td, get_theta, get_ti, get_v0, mo,
    set_cin, set_csp, set_ctrl, set_fs, set_kc, set_mode, set_scen, set_sigma,
    set_td, set_theta, set_ti, set_v0,
):
    mode_radio = mo.ui.radio(
        options=["Manual", "Automatic"],
        value=get_mode(),
        on_change=set_mode,
        label="Control mode (Manual: you move the valve; Automatic: the controller does)",
    )
    # Radio, not dropdown: Marimo's dropdown renders white with
    # near-white text under the dark theme variables (unreadable), while
    # radio labels follow the page text colours. Variable name kept so
    # downstream cells are untouched.
    controller_dropdown = mo.ui.radio(
        options=["Proportional only",
                 "Proportional + Integral",
                 "Proportional + Integral + Derivative"],
        value=get_ctrl(),
        on_change=set_ctrl,
        label="Controller type — Automatic mode only",
    )
    scenario_dropdown = mo.ui.radio(
        options=["No change (stay at setpoint)",
                 "Setpoint change at 5 min (+0.3%)",
                 "Bad bale: incoming consistency 8% to 10% at 5 min",
                 "Clean batch: incoming consistency 8% to 6.5% at 5 min",
                 "Downstream demand +15% at 5 min"],
        value=get_scen(),
        on_change=set_scen,
        label="Event at 5 minutes",
    )
    kc_slider = mo.ui.slider(10, 400, step=5, value=get_kc(), on_change=set_kc,
                             label="Controller gain Kc (litres/min per % point)")
    ti_slider = mo.ui.slider(0.5, 20.0, step=0.5, value=get_ti(), on_change=set_ti,
                             label="Integral (reset) time τi (minutes)")
    td_slider = mo.ui.slider(0.0, 2.0, step=0.1, value=get_td(), on_change=set_td,
                             label="Derivative time τd (minutes)")
    theta_slider = mo.ui.slider(0.0, 2.0, step=0.1, value=get_theta(), on_change=set_theta,
                                label="Dead time theta (minutes)")
    csp_slider = mo.ui.slider(2.5, 3.5, step=0.1, value=get_csp(), on_change=set_csp,
                              label="Consistency setpoint (%)")
    cin_slider = mo.ui.slider(6.0, 10.0, step=0.5, value=get_cin(), on_change=set_cin,
                              label="Incoming consistency before the event (%)")
    fs_slider = mo.ui.slider(80, 120, step=5, value=get_fs(), on_change=set_fs,
                             label="Thick-stock flow (litres/min)")
    sigma_slider = mo.ui.slider(0.0, 0.15, step=0.01, value=get_sigma(), on_change=set_sigma,
                                label="Measurement noise sigma (% points)")
    v0_slider = mo.ui.slider(1200, 3000, step=100, value=get_v0(), on_change=set_v0,
                             label="Starting chest volume (litres)")
    return (
        cin_slider, controller_dropdown, csp_slider, fs_slider, kc_slider,
        mode_radio, scenario_dropdown, sigma_slider,
        td_slider, theta_slider, ti_slider, v0_slider,
    )


@app.cell(hide_code=True)
def _(
    mo, set_cin, set_csp, set_ctrl, set_fs, set_kc, set_mode, set_scen,
    set_sigma, set_theta, set_ti, set_v0,
):
    _bad_bale = "Bad bale: incoming consistency 8% to 10% at 5 min"

    def _reset_process():
        # Presets also restore the nominal process conditions, so a noisy or
        # low-volume experiment from an earlier question cannot leak into a
        # preset run and make it look badly tuned.
        set_csp(3.0)
        set_cin(8.0)
        set_fs(100)
        set_sigma(0.03)
        set_v0(2000)

    def _preset_p_only(_value):
        set_mode("Automatic")
        set_ctrl("Proportional only")
        set_kc(120)
        set_theta(0.5)
        set_scen(_bad_bale)
        _reset_process()

    def _preset_pi(_value):
        set_mode("Automatic")
        set_ctrl("Proportional + Integral")
        set_kc(120)
        set_ti(4.0)
        set_theta(0.5)
        set_scen(_bad_bale)
        _reset_process()

    def _preset_aggressive(_value):
        set_mode("Automatic")
        set_ctrl("Proportional + Integral")
        set_kc(300)
        set_ti(1.5)
        set_theta(2.0)
        set_scen(_bad_bale)
        _reset_process()

    preset_box = mo.vstack(
        [
            mo.ui.button(label="Preset: P-only (offset demo)", kind="neutral",
                         on_change=_preset_p_only),
            mo.ui.button(label="Preset: Well-tuned PI", kind="neutral",
                         on_change=_preset_pi),
            mo.ui.button(label="Preset: Aggressive PI + high dead time (oscillation)",
                         kind="neutral", on_change=_preset_aggressive),
            mo.Html(
                "<div style='color:#94A3B8;font-size:0.88em'>Presets set the mode, "
                "controller, tuning, dead time, and event in one click, and restore "
                "the standard process conditions (setpoint 3.0%, incoming 8%, stock "
                "flow 100 litres per minute, noise 0.03, chest volume 2000 litres).</div>"
            ),
        ]
    )
    return (preset_box,)


@app.cell(hide_code=True)
def _(mo):
    valve_slider = mo.ui.slider(0, 100, step=1, value=48,
                                label="Water valve opening (%) — Manual mode only")
    step_radio = mo.ui.radio(
        options={
            "1. Recycled paper receiving": "1",
            "2. Hydrapulper": "2",
            "3. High-density cleaning": "3",
            "4. Pressure screening": "4",
            "5. Low-density cleaning": "5",
            "6. Thickener / washer": "6",
            "7. Blending / stock chest": "7",
            "8. Refining": "8",
            "9. Dilution and consistency control": "9",
            "10. Machine chest and paper machine": "10",
        },
        value="9. Dilution and consistency control",
        label="Explore the mill — choose a step and the diagram and explanation panel below will update",
    )
    import random as _random

    def _shuffled(_opts):
        # Randomize the display order of each question's options so the
        # correct answer is not always first. Values (and therefore scoring
        # and feedback) are unchanged; the order is re-rolled on each load.
        _items = list(_opts.items())
        _random.shuffle(_items)
        return dict(_items)

    q1 = mo.ui.radio(
        options=_shuffled({
            "The controller believes the stock is too thin, so it reduces the dilution water, and the true consistency rises above the setpoint while the displayed value still looks correct": "bias_up",
            "The controller believes the stock is too thick, so it adds more dilution water, and the true consistency falls below the setpoint while the displayed value still looks correct": "bias_down",
            "The controller detects the fouling on its own and corrects the reading, so the true consistency stays at the setpoint and the displayed value stays correct as well": "auto_correct",
            "The controller ignores the measured value completely and holds the water valve where it was, so the true consistency stays exactly where it was before the fouling began": "ignores",
        }),
        label="Question 1. The consistency sensor slowly becomes coated with fibre and begins reading 0.4 percentage points lower than the true consistency. What does the controller do, and what happens to the real stock?",
    )
    q2 = mo.ui.radio(
        options=_shuffled({
            "The valve is saturated because it cannot open any further, and the integral action that kept building up during saturation causes a large overshoot in the opposite direction once the thick bale has passed": "windup",
            "The valve is saturated because it cannot open any further, and the integral action stops building up by itself, so the consistency returns smoothly to the setpoint once the thick bale has passed": "no_windup",
            "The valve has failed mechanically and will never move again, and the integral action has no effect at all on what happens once the thick bale has passed the sensor": "failed",
            "The valve is saturated because it is fully closed, and the integral action that kept building up causes the consistency to rise even higher once the thick bale has passed": "closed",
        }),
        label="Question 2. A very thick bale raises the incoming consistency so much that the water valve opens fully, stays at 100 percent, and the consistency is still above the setpoint. What is this situation called, and what extra problem can appear when the bale passes?",
    )
    q3 = mo.ui.radio(
        options=_shuffled({
            "It is a disturbance, because it is a change in the incoming stock that the controller did not cause and cannot prevent, so the controller can only react to it after it affects the measurement": "disturbance",
            "It is a setpoint change, because the desired consistency for the paper machine changes every time a different bale enters the pulper at the start of the line": "setpoint",
            "It is the manipulated variable, because the incoming consistency is the quantity the controller adjusts directly in order to hold the outgoing consistency constant": "manipulated",
            "It is measurement noise, because any change in the incoming stock is random and averages out to zero before it can affect the consistency leaving the chest": "noise",
        }),
        label="Question 3. Recycled bales vary from load to load, so the consistency of the stock entering the dilution step keeps stepping up and down. In the language of the model on the Dynamics & Control tab, what is this variation?",
    )
    q4 = mo.ui.radio(
        options=_shuffled({
            "The extra dead time means the controller keeps acting on old measurements and over-corrects, so the loop oscillates, and it needs gentler tuning with a smaller gain and slower integral action": "deadtime",
            "The extra dead time means the controller receives the measurements sooner than before, so it corrects too early, and it needs stronger tuning with a larger gain and faster integral action": "sooner",
            "The extra dead time has no effect on the loop at all, because dead time changes only the displayed value and never changes the way the controller behaves in practice": "no_effect",
            "The extra dead time makes the chest respond faster than before, because less stock is waiting in the line, and a faster process is always easier for the controller to handle well": "faster",
        }),
        label="Question 4. A sensor line becomes partly plugged, which doubles the time between a real change in consistency and the moment the measurement shows it. A loop that was well tuned before now begins to oscillate. Why does this happen?",
    )
    q5 = mo.ui.radio(
        options=_shuffled({
            "A nearly empty chest holds very little stock, so the same change in water flow changes the consistency much faster, and tuning that was suitable for a full chest is now too aggressive for the faster process": "small_volume",
            "A nearly empty chest holds very little stock, so the consistency cannot change at all until the chest fills again, and the controller appears to stop working for a long period of time": "no_change",
            "A nearly empty chest means the sensor is measuring mostly water, so the controller is misled, and the real problem is a measurement fault rather than a change in the process itself": "sensor_water",
            "A nearly empty chest changes only the level indication on the screen, because the volume of stock in the chest has no effect on how quickly the consistency responds to water": "level_only",
        }),
        label="Question 5. During a production surge the stock chest runs nearly empty. The consistency loop, which behaved well all week, suddenly becomes jumpy and hard to control. Why does the level in the chest matter to the control loop?",
    )
    q6 = mo.ui.radio(
        options=_shuffled({
            "Derivative action responds to how fast the measurement changes, and noise makes that rate of change look enormous, so the valve chatters, and mills usually use proportional and integral action only, or heavily filtered derivative action, on consistency loops": "deriv_noise",
            "Derivative action responds to the size of the measurement, and noise makes the measurement look much larger than it is, so the valve opens too far and then stays open for a long time afterwards": "deriv_size",
            "Derivative action is designed only for temperature loops, and using it on any consistency loop always makes the valve chatter, no matter how clean and steady the measurement signal happens to be": "temp_only",
            "Derivative action slows the controller down so much that it cannot keep up with the noise, so the valve moves in a slow regular cycle, and mills usually respond by increasing the derivative action further": "deriv_slow",
        }),
        label="Question 6. An engineer adds strong derivative action to a consistency loop whose measurement is noisy. The water valve begins moving rapidly back and forth. Why does this happen, and what do mills usually do instead?",
    )
    return (q1, q2, q3, q4, q5, q6, step_radio, valve_slider)


@app.cell(hide_code=True)
def _(
    AMBER, BLUE, GREY, NAVY, RED, SLATE, TEAL,
    cin_slider, compute_metrics, controller_dropdown, csp_slider, fs_slider,
    kc_slider, mode_radio, np, plt, scenario_dropdown, sigma_slider, simulate,
    td_slider, theta_slider, ti_slider, v0_slider, valve_slider,
):
    res = simulate(
        mode=mode_radio.value,
        controller=controller_dropdown.value,
        valve_pct=float(valve_slider.value),
        Kc=float(kc_slider.value),
        Ti=float(ti_slider.value),
        Td=float(td_slider.value),
        Csp=float(csp_slider.value),
        scenario=scenario_dropdown.value,
        Cin_base=float(cin_slider.value),
        Fs=float(fs_slider.value),
        theta=float(theta_slider.value),
        sigma=float(sigma_slider.value),
        V0=float(v0_slider.value),
    )
    met = compute_metrics(res)
    t, C, Cm, Fw, V, Csp_s = res["t"], res["C"], res["Cmeas"], res["Fw"], res["V"], res["Csp"]

    # Plot 1 — consistency
    fig1, ax1 = plt.subplots(figsize=(7.6, 3.2))
    ax1.fill_between(t, Csp_s - 0.1, Csp_s + 0.1, color=TEAL, alpha=0.08,
                     label="Setpoint ± 0.1 percentage points")
    ax1.plot(t, Cm, color=GREY, lw=0.7, label="Measured consistency (delayed, noisy)")
    ax1.plot(t, C, color=TEAL, lw=2.2, label="True consistency")
    ax1.plot(t, Csp_s, color=AMBER, lw=1.6, ls="--", label="Setpoint")
    ax1.axvline(5.0, color=SLATE, lw=0.9, ls=":")
    ax1.set_xlim(0, 60)
    ax1.set_xlabel("Time (minutes)")
    ax1.set_ylabel("Consistency (%)")
    ax1.set_title("Consistency response — true, measured, and setpoint", color=NAVY, weight="bold", fontsize=11)
    ax1.legend(loc="best", fontsize=8, facecolor="#1E293B", edgecolor="#334155", labelcolor="#E2E8F0")
    fig1.tight_layout()

    # Plot 2 — dilution water flow
    fig2, ax2 = plt.subplots(figsize=(7.6, 2.6))
    ax2.plot(t, Fw, color=BLUE, lw=2.0, label="Dilution-water flow")
    ax2.axhline(350, color=RED, lw=1.0, ls="--", label="Valve fully open (350 litres per minute)")
    ax2.axhline(0, color=SLATE, lw=0.8)
    ax2.axvline(5.0, color=SLATE, lw=0.9, ls=":")
    if res["saturated"]:
        # Badge sits near the limit the valve actually hit (top if it
        # saturated open, bottom if it saturated shut) and near the middle
        # of the saturated stretch in time, so it labels the event itself.
        _sat_y = 330 if float(np.max(Fw)) >= 349.0 else 15
        _sat_idx = np.where((Fw >= 349.0) | (Fw <= 1.0))[0]
        _sat_t = float(np.clip(np.median(t[_sat_idx]), 8, 42)) if len(_sat_idx) else 30
        ax2.annotate("Valve saturated — fully open or fully closed",
                     xy=(_sat_t, _sat_y), fontsize=9, color=RED, weight="bold")
    ax2.set_xlim(0, 60)
    ax2.set_xlabel("Time (minutes)")
    ax2.set_ylabel("Water flow (litres per minute)")
    ax2.set_title("Dilution-water flow — the manipulated variable", color=NAVY, weight="bold", fontsize=11)
    ax2.legend(loc="best", fontsize=8, facecolor="#1E293B", edgecolor="#334155", labelcolor="#E2E8F0")
    fig2.tight_layout()

    # Plot 3 — chest volume
    fig3, ax3 = plt.subplots(figsize=(7.6, 2.6))
    ax3.plot(t, V, color=SLATE, lw=2.0, label="Chest volume")
    ax3.axhline(3200, color=RED, lw=1.0, ls="--", label="Chest full limit (3,200 litres)")
    ax3.axhline(800, color=RED, lw=1.0, ls="--", label="Chest empty limit (800 litres)")
    ax3.axvline(5.0, color=SLATE, lw=0.9, ls=":")
    ax3.set_xlim(0, 60)
    ax3.set_xlabel("Time (minutes)")
    ax3.set_ylabel("Volume (litres)")
    ax3.set_title("Stock chest volume — a fuller chest responds more slowly", color=NAVY, weight="bold", fontsize=11)
    ax3.legend(loc="best", fontsize=8, facecolor="#1E293B", edgecolor="#334155", labelcolor="#E2E8F0")
    fig3.tight_layout()

    _settle_txt = ("did not settle within the 60-minute run" if met["settling"] is None
                   else f"{met['settling']:.1f} minutes after the 5-minute event")
    _os_name = ("Overshoot" if abs(float(Csp_s[-1]) - float(Csp_s[0])) > 1e-9
                else "Overshoot past setpoint")
    metrics_md = (
        "## Results for this run\n\n"
        "| Measure | Plain meaning | Value for this run |\n"
        "|---|---|---|\n"
        f"| {_os_name} | How far past the setpoint the consistency went, compared with the size of the change | {met['overshoot_pct']:.1f}% |\n"
        f"| Settling time | How long until the consistency gets within 0.1 percentage points of the setpoint and stays there | {_settle_txt} |\n"
        f"| Steady-state error | The gap that remains between the consistency and the setpoint once everything has calmed down (average over the final 10 minutes) | {met['sse']:+.3f} percentage points |\n"
        f"| Integral of absolute error (advanced) | One number for the total time spent away from the setpoint — lower is better | {met['iae']:.2f} percentage-point minutes |\n\n"
        f"Starting steady water flow for these settings: <span style='color:#F8FAFC;font-weight:700'>{res['Fw_bias']:.1f} litres per minute</span>. "
        f"{'<span style="color:#F8FAFC;font-weight:700">The valve saturated during this run</span> — it spent time fully open or fully closed, so the controller was asking for more than the valve could deliver. ' if res['saturated'] else ''}"
        f"{'<span style="color:#F8FAFC;font-weight:700">Chest warning:</span> the chest reached its low limit — the response becomes very fast and the pump would risk cavitation. ' if res['chest_flag'] == 'low' else ''}"
        f"{'<span style="color:#F8FAFC;font-weight:700">Chest warning:</span> the chest reached its high limit — overflow risk. ' if res['chest_flag'] == 'high' else ''}"
    )

    _mode_name = ("manual control" if mode_radio.value == "Manual" else controller_dropdown.value)
    if mode_radio.value == "Manual":
        _p1 = (f"Under manual control the water flow never changes on its own, so after the event at "
               f"5 minutes the consistency simply moves to a new value and stays there — the steady-state "
               f"error of {met['sse']:+.3f} percentage points is whatever your fixed valve position leaves behind.")
    elif controller_dropdown.value == "Proportional only":
        _p1 = (f"With proportional-only control, an offset is expected: the controller only reacts to the "
               f"present error, so a permanent error of {met['sse']:+.3f} percentage points is needed to hold "
               f"the extra water flow this run requires. The overshoot for this run was {met['overshoot_pct']:.1f}%.")
    else:
        _p1 = (f"With integral action in the controller, the steady-state error is driven toward zero — "
               f"for this run it is {met['sse']:+.3f} percentage points — because the integral term keeps "
               f"adjusting the water flow until the error disappears. The overshoot for this run was "
               f"{met['overshoot_pct']:.1f}%.")
    if met["settling"] is None:
        _p2 = ("The consistency did not settle within 0.1 percentage points of the setpoint during this run. "
               "That happens when a permanent offset remains, when the valve is saturated, or when the tuning "
               "is so aggressive that the loop keeps oscillating.")
    else:
        _p2 = (f"The consistency settled {_settle_txt}. A fuller chest or a larger dead time would make this "
               f"longer, because the controller must wait longer to see the result of each correction it makes.")
    interpretation_md = (
        "### Reading this result\n\n"
        f"<span style='color:#F8FAFC;font-weight:700'>Mode: {_mode_name}.</span> {_p1}\n\n"
        f"{_p2}\n\n"
        "Compare runs fairly: change one thing at a time. A useful sequence is the bad-bale scenario under "
        "proportional-only control, then proportional plus integral control with the same gain — the only "
        "difference you should see is the offset disappearing."
    )
    return fig1, fig2, fig3, interpretation_md, metrics_md


@app.cell(hide_code=True)
def _(q1, q2, q3, q4, q5, q6):
    _answers = {"q1": "bias_up", "q2": "windup", "q3": "disturbance",
                "q4": "deadtime", "q5": "small_volume", "q6": "deriv_noise"}
    _given = {"q1": q1.value, "q2": q2.value, "q3": q3.value,
              "q4": q4.value, "q5": q5.value, "q6": q6.value}
    _explain = {
        "q1": "A controller can only control what it measures. The fouled sensor reports stock that is thinner than the truth, so the controller cuts the water, and the real consistency climbs above the setpoint while the screen shows a perfect 3.0 percent. <span style='color:#F8FAFC;font-weight:700'>Try it in the simulator:</span> there is no fouling control, but watch the grey measured line versus the green true line whenever noise or dead time is large — the controller only ever sees the grey one.",
        "q2": "A valve at 100 percent is saturated: it has nothing left to give. If the integral term keeps adding up the error during saturation, that stored-up action is released all at once when the disturbance passes, producing a large overshoot the other way — integral windup. The simulator uses anti-windup, which pauses the integral while the valve is saturated. <span style='color:#F8FAFC;font-weight:700'>Try it in the simulator:</span> choose the bad-bale scenario, raise the incoming consistency, and look for the valve-saturated warning on the water-flow plot.",
        "q3": "A disturbance is any change that enters the process from outside the loop: the controller did not cause it and cannot stop it happening. Feedback can only react after the disturbance has begun to change the measurement. Bale-to-bale variation is the classic recycled-mill disturbance. <span style='color:#F8FAFC;font-weight:700'>Try it in the simulator:</span> the bad-bale and clean-batch scenarios are exactly this — a step disturbance in the incoming consistency at 5 minutes.",
        "q4": "Dead time is time during which the controller is acting on old information. Doubling it means every correction is based on a staler measurement, so the controller over-corrects, then over-corrects back — oscillation. The standard fix is gentler tuning: smaller controller gain and slower integral action. <span style='color:#F8FAFC;font-weight:700'>Try it in the simulator:</span> keep the tuning fixed and raise the dead-time slider from 0.5 to 2.0 minutes, and watch the response become more oscillatory.",
        "q5": "The chest volume sits in the denominator of the consistency balance, so it sets how fast the consistency can change. A small volume means a fast process: the same valve movement now produces a much quicker, larger change, and tuning chosen for a slow, full chest overshoots and rings. <span style='color:#F8FAFC;font-weight:700'>Try it in the simulator:</span> run the same bad-bale scenario with the starting chest volume at 3,000 litres and then at 1,200 litres, and compare the settling times.",
        "q6": "Derivative action multiplies the rate of change of the measurement. Noise is nothing but very fast small changes, so the derivative term turns a slightly fuzzy measurement into huge, rapid valve commands — chattering that wears the valve and helps nothing. That is why real consistency loops are usually proportional plus integral, or use a heavily filtered derivative. <span style='color:#F8FAFC;font-weight:700'>Try it in the simulator:</span> set the noise to 0.15, choose proportional plus integral plus derivative, and compare the water-flow plot with the same run under proportional plus integral alone.",
    }
    _score = sum(1 for _k in _answers if _given[_k] == _answers[_k])
    _done = sum(1 for _v in _given.values() if _v is not None)
    # Per-question feedback banners, shown directly under each question.
    q_fb = {}
    for _qid in _answers:
        _g = _given[_qid]
        if _g is None:
            q_fb[_qid] = ""
        else:
            _ok = _g == _answers[_qid]
            _bg = "#052E16" if _ok else "#2A0E0E"
            _bd = "#22C55E" if _ok else "#F87171"
            _mark = "Correct." if _ok else "Not quite."
            q_fb[_qid] = (
                f"<div style='background:{_bg};border:1px solid {_bd};border-radius:8px;"
                f"padding:10px 14px;color:#E2E8F0;margin:4px 0 20px'>"
                f"<span style='color:#F8FAFC;font-weight:700'>{_mark}</span> {_explain[_qid]}</div>"
            )
    if _done == 0:
        quiz_score = ""
    else:
        quiz_score = (
            f"<span style='color:#F8FAFC;font-weight:700'>Score so far: {_score} out of "
            f"{_done} answered</span> ({_score} out of 6 in total)"
        )
        if _done == 6:
            quiz_score += (
                f"\n\n<span style='color:#F8FAFC;font-weight:700'>Finished: {_score} out of 6.</span> "
                "Every one of these failures is a control problem wearing mill clothing — "
                "sensor, valve, disturbance, dead time, process change, and noise."
            )
    return (q_fb, quiz_score)


@app.cell(hide_code=True)
def _(
    cin_slider, controller_dropdown, csp_slider, fig1, fig2, fig3, fs_slider,
    interpretation_md, kc_slider, metrics_md, mo, mode_radio, preset_box, q1, q2, q3, q4,
    q5, q6, q_fb, quiz_score, scenario_dropdown, sigma_slider, step_radio, td_slider,
    theta_slider, ti_slider, v0_slider, valve_slider,
):
    _sel = step_radio.value or "9"
    _steps = [
        ("1", "Recycled paper receiving", "in bales", "— (dry bales)",
         "Old boxes, office paper, and newsprint arrive in bales containing plastic, tape, and metal. Sorting here stops the worst contaminants before they can damage equipment downstream.",
         "If skipped", "Damage and jams later \u2014 a problem no controller can fix."),
        ("2", "Hydrapulper", "tears bales apart", "~14%",
         "A large tank with a powerful rotor tears the bales apart in water into individual fibres. It works best thick, around 12\u201315 percent consistency, because fibre-on-fibre friction helps pull the paper apart.",
         "Key idea", "Consistency means percentage of fibre by weight \u2014 14 percent means 14 units of fibre in every 100 units of slurry. Thick is good for pulping but impossible to pump far or form into paper, so dilution from this point on is unavoidable."),
        ("3", "High-density cleaning", "heavy rejects out", "~5\u20136% after dilution",
         "The thick stock is spun in a cyclone. Heavy material (staples, sand, glass) is thrown outward and rejected; the fibre stays.",
         "If skipped", "Heavy debris wears pumps, plugs screens, and puts holes in the finished sheet."),
        ("4", "Pressure screening", "diluted to ~5\u20136%", "~5\u20136%",
         "Stock, diluted so it can flow through fine slots, passes a slotted basket. Good fibres pass; large flakes, plastic, and un-pulped bundles are rejected for re-processing.",
         "If skipped", "Lumps reach the paper machine \u2014 poor sheet formation and sheet breaks."),
        ("5", "Low-density cleaning", "fine dirt out", "~5\u20136%",
         "A second set of smaller cyclones at lower consistency removes fine sand and dirt the screens missed. Recycled fibre is especially dirty, so mills need both cleaning stages.",
         "Control link", "Cleaner rejects change the flow arriving downstream. Anything upstream that changes what arrives at the chest is called a disturbance \u2014 the reason control is needed at all."),
        ("6", "Thickener / washer", "back up to ~8%", "~8%",
         "A rotating drum removes water (with dissolved ink and ash), raising consistency back up to about 8 percent. The mill can then store concentrated stock and dilute it deliberately in the next step, instead of accepting whatever consistency upstream happens to deliver.",
         "Key idea", "Consistency does not only go down. Thickening is what gives the controller room to act."),
        ("7", "Blending / stock chest", "level changes here", "~8%",
         "A large agitated tank holding hours of stock. It smooths out the variability between recycled bales and feeds the rest of the mill steadily.",
         "Dynamics link", "The agitator justifies the perfect mixing assumption \u2014 consistency is the same everywhere in the chest. The chest volume is also why the process is slow: the larger the volume, the slower consistency responds to any change in water flow. When inflow and outflow differ, the level \u2014 and therefore the volume and the response speed \u2014 changes."),
        ("8", "Refining", "fibre development", "~8%",
         "Stock passes through refiners \u2014 machines whose rotating discs, faced with barred plates, work the fibres, rubbing and flexing them so their surfaces fray and bond better in the sheet. Refining develops the sheet's strength and sets how fast water drains from the fibres on the paper machine (the freeness). It changes the fibre itself, not the consistency: stock leaves at the same ~8 percent it entered.",
         "Control link", "Refining sits between the blend chest and the dilution step, so everything it does arrives at the controller as an upstream disturbance: changes in refiner load alter the stock's character and drainage, and a refiner trip sends a slug of unrefined stock down the line. The consistency loop cannot see refining directly \u2014 it only sees the result at its sensor, which is exactly why feedback is needed."),
        ("9", "Dilution + consistency control", "CONTROLLED TO 3.0%", "3.0% (controlled)",
         "Thick stock (about 8 percent) leaves the chest and dilution water is added through a control valve to reach the target of 3.0 percent. A consistency sensor in the pipe after the mixing point measures the result and reports it to the controller. In a real mill the water is usually added at the suction of the stock pump, whose impeller does the mixing, and the transmitter sits a few metres down the discharge pipe \u2014 so most of the dead time is the stock travelling down that pipe, not the chest.",
         "The loop, in plain words", "Measure the consistency, compare it with the 3.0 percent setpoint \u2014 if it is too thick, open the water valve more; if too thin, close it \u2014 then measure again. This repeating cycle is feedback control, and it is the subject of the rest of this site. If uncontrolled, every change in bale quality, cleaning, and thickening upstream passes straight through to the paper machine."),
        ("10", "Machine chest + paper machine", "steady 3.0% feed", "3.0%",
         "Holds the finished 3.0 percent stock and feeds the paper machine steadily, buffering it against short upsets.",
         "If consistency is wrong here", "Too thick gives a heavy, uneven sheet and sheet breaks. Too thin gives a weak sheet, wastes fibre, and forces the machine to remove excess water."),
    ]
    _boxes = ""
    for _key, _name, _note, _cons, _why, _elabel, _extra in _steps:
        _is_sel = _key == _sel
        _is_ctrl = _key == "9"
        _border = "#2DD4BF" if _is_sel else ("#F59E0B" if _is_ctrl else "#10B981")
        _bw = "4px" if _is_sel else ("2.5px" if _is_ctrl else "2px")
        _bg = "#134E4A" if _is_sel else ("#241A06" if _is_ctrl else "#0B2420")
        _shadow = "box-shadow:0 4px 14px rgba(45,212,191,0.45);transform:scale(1.05);" if _is_sel else ""
        _boxes += (
            f"<div style='flex:1 1 118px;border:{_bw} solid {_border};background:{_bg};"
            f"border-radius:8px;padding:8px 6px;text-align:center;{_shadow}'>"
            f"<div style='color:#94A3B8;font-size:0.8em'>Step {_key}</div>"
            f"<div style='color:#E2E8F0;font-weight:700;font-size:0.92em'>{_name}</div>"
            f"<div style='color:{'#F59E0B' if _is_ctrl else '#94A3B8'};font-size:0.8em'>{_note}</div></div>"
            + ("<div style='align-self:center;color:#E2E8F0;font-size:1.2em'>&#8594;</div>" if _key != "10" else "")
        )
    flow_html = (
        "<div style='border:1px solid #334155;border-radius:10px;padding:14px;background:#0F172A'>"
        "<div style='background:#1E293B;border-radius:6px;padding:8px 12px;color:#34D399;"
        "font-weight:700;margin-bottom:10px'>Consistency trajectory: about 14% at the pulper &#8594; "
        "5\u20136% for screening &#8594; back up to about 8% after the thickener &#8594; "
        "refining at about 8% &#8594; "
        "<span style='color:#F59E0B'>controlled to 3.0% at Step 9</span> &#8594; paper machine</div>"
        f"<div style='display:flex;flex-wrap:wrap;gap:4px;align-items:stretch'>{_boxes}</div>"
        "<div style='margin-top:10px;color:#94A3B8;font-size:0.92em'>The step you selected above is "
        "highlighted in turquoise on the diagram, and explained in the panel directly below. "
        "Step 9 carries an amber border (unless it is the step you have selected) because it is the step that holds the target.</div></div>"
    )
    _sel_step = next(_s for _s in _steps if _s[0] == _sel)
    detail_html = (
        "<div style='border:1px solid #334155;border-left:6px solid #2DD4BF;border-radius:10px;"
        "padding:16px 20px;background:#0E2A30'>"
        f"<div style='color:#94A3B8;font-size:0.85em;font-weight:700;letter-spacing:1px'>STEP {_sel_step[0]} OF 10</div>"
        f"<div style='color:#E2E8F0;font-size:1.35em;font-weight:800;margin:2px 0 6px'>{_sel_step[1]}</div>"
        f"<div style='display:inline-block;background:#111E33;color:white;border-radius:999px;"
        f"padding:3px 12px;font-size:0.9em;margin-bottom:10px'>Consistency here: {_sel_step[3]}</div>"
        f"<p style='color:#E2E8F0;margin:0 0 8px'><strong>Why it is needed:</strong> {_sel_step[4]}</p>"
        f"<p style='color:#E2E8F0;margin:0'><strong>{_sel_step[5]}:</strong> {_sel_step[6]}</p></div>"
    )
    # Inline-styled HTML table (not a markdown table): Marimo's markdown
    # table striping and prose colours cannot be reached by notebook CSS
    # in the exported app, while inline styles always apply.
    _ov_rows = [
        ("1. Recycled paper receiving", "Sorts bales and removes worst contaminants", "\u2014 (dry bales)"),
        ("2. Hydrapulper", "Tears bales apart into individual fibres", "~14%"),
        ("3. High-density cleaning", "Cyclone throws out heavy debris", "~5\u20136%"),
        ("4. Pressure screening", "Slotted basket rejects lumps and plastic", "~5\u20136%"),
        ("5. Low-density cleaning", "Small cyclones remove fine sand and dirt", "~5\u20136%"),
        ("6. Thickener / washer", "Drum removes water and thickens stock", "~8%"),
        ("7. Blending / stock chest", "Agitated tank smooths bale variability", "~8%"),
        ("8. Refining", "Disc refiners develop the fibres \u2014 strength and drainage", "~8%"),
        ("9. Dilution and consistency control", "Adds water to hit the target exactly", "3.0%"),
        ("10. Machine chest and paper machine", "Buffers and feeds the paper machine", "3.0%"),
    ]
    _ov_body = "".join(
        f"<tr style='background:{'#0F172A' if _i % 2 == 0 else '#16233B'}'>"
        f"<td style='padding:8px 12px;color:#E2E8F0;border-bottom:1px solid #334155'>{_r[0]}</td>"
        f"<td style='padding:8px 12px;color:#E2E8F0;border-bottom:1px solid #334155'>{_r[1]}</td>"
        f"<td style='padding:8px 12px;color:#2DD4BF;font-weight:700;border-bottom:1px solid #334155'>{_r[2]}</td></tr>"
        for _i, _r in enumerate(_ov_rows)
    )
    overview_md = mo.Html(
        "<div style='margin:10px 0'>"
        "<div style='color:#F8FAFC;font-size:1.15em;font-weight:800;margin-bottom:8px'>The whole line at a glance</div>"
        "<table style='border-collapse:collapse;width:100%;background:#0F172A;border:1px solid #334155'>"
        "<thead><tr style='background:#1E293B'>"
        "<th style='text-align:left;padding:8px 12px;color:#F8FAFC;border-bottom:2px solid #22C55E'>Step</th>"
        "<th style='text-align:left;padding:8px 12px;color:#F8FAFC;border-bottom:2px solid #22C55E'>What it does</th>"
        "<th style='text-align:left;padding:8px 12px;color:#F8FAFC;border-bottom:2px solid #22C55E'>Consistency</th>"
        f"</tr></thead><tbody>{_ov_body}</tbody></table></div>"
    )
    takeaway_html = (
        "<div style='border-left:6px solid #10B981;background:#0B2420;border-radius:8px;"
        "padding:12px 18px;color:#E2E8F0;font-size:1.05em'>Everything before Step 9 creates "
        "variability. <strong>Step 9 is where control fights it.</strong> Amber marks the "
        "target and the Step 9 control step. On the piping and instrumentation diagram in "
        "the Dynamics &amp; Control section, cyan dashed lines mark the feedback signals: "
        "consistency sensor &#8594; controller &#8594; dilution-water valve.</div>"
    )

    _stat_cards = ""
    for _big, _lab, _col in [
        ("14%", "consistency at the pulper", "#22C55E"),
        ("8%", "thick stock from the thickener", "#22C55E"),
        ("3.0%", "controlled target to the paper machine", "#F59E0B"),
    ]:
        _stat_cards += (
            f"<div style='background:#1E293B;border-radius:10px;padding:14px 18px;flex:1 1 180px'>"
            f"<div style='color:{_col};font-size:1.9em;font-weight:800;line-height:1.1'>{_big}</div>"
            f"<div style='color:#94A3B8'>{_lab}</div></div>"
        )
    header_hero = mo.Html(
        "<div style='background:linear-gradient(120deg,#0B1220 0%,#0C2B26 55%,#065F46 100%);"
        "padding:34px 30px 28px;border-radius:12px;color:white'>"
        "<div style='font-size:0.85em;letter-spacing:2px;color:#2DD4BF;font-weight:700'>"
        "PROCESS DYNAMICS &amp; CONTROL \u00b7 RECYCLED PAPER MILL</div>"
        "<h1 style='color:white;margin:10px 0 6px;font-size:2.6em;font-weight:800;line-height:1.1'>"
        "Pulp Consistency Control</h1>"
        "<p style='color:#E2E8F0;margin:0 0 22px;font-size:1.18em;max-width:660px'>"
        "How a recycled paper mill holds stock at exactly 3% \u2014 and what happens when it can\u2019t</p>"
        f"<div style='display:flex;flex-wrap:wrap;gap:12px'>{_stat_cards}</div></div>"
    )
    header_intro = mo.md(
        """
        Recycled paper does not arrive at a paper machine ready to use. It arrives in bales,
        is torn apart in water, cleaned, screened, thickened, stored, and finally diluted to
        exactly the right thickness \u2014 its <span style='color:#F8FAFC;font-weight:700'>consistency</span> \u2014 before it can become paper again.
        This site follows that journey, builds a simple mathematical model of the most
        important control loop in it, and then lets you operate that loop yourself: first by
        hand, then with an automatic controller you tune.
        """
    )

    primer1 = mo.md(
        r"""

        <span style='color:#F8FAFC;font-weight:700'>Consistency is the percentage of solid fibre in a mixture of fibre and water, by weight.</span>
        That mixture is called <span style='color:#F8FAFC;font-weight:700'>stock</span> (or slurry). If a sample of stock weighs 100 units and
        contains 14 units of dry fibre and 86 units of water, its consistency is 14 percent.

        Consistency is the single most important property of stock on its way to a paper
        machine, because it decides almost everything about the paper that comes out:

        - <span style='color:#F8FAFC;font-weight:700'>Too thick</span> — the stock is hard to pump, forms an uneven sheet, and can cause the
          sheet to break on the machine.
        - <span style='color:#F8FAFC;font-weight:700'>Too thin</span> — the sheet is weak, fibre is wasted, and the machine must work harder
          to remove all the extra water.

        At the start of a recycled fibre line the stock is deliberately thick — about
        <span style='color:#F8FAFC;font-weight:700'>14 percent</span> in the pulper — because thick stock tears itself apart better. By the
        time it reaches the paper machine it must be down to about <span style='color:#F8FAFC;font-weight:700'>3.0 percent</span>: thin enough
        to pump and to form an even sheet, thick enough not to waste water and fibre. Getting
        from 14 percent down to a steady 3.0 percent, and *holding* it there while everything
        upstream keeps changing, is the control problem this site is about. The 3.0 percent
        figure is this mill's design target, used throughout the site for teaching.
        """
    )

    diagram_intro = mo.md(
        """
        The diagram below shows the whole line from bales to paper machine. Read it left to
        right. <span style='color:#F8FAFC;font-weight:700'>Choose a step with the selector above the diagram</span> \u2014 the diagram highlights
        your step, and the panel underneath explains it: what it does, why the process cannot
        do without it, and what goes wrong if it is skipped or misbehaves. Step 9, dilution
        and consistency control, is the one unit this site models and simulates \u2014 it is
        selected for you to start with.
        """
    )

    primer2 = mo.md(
        r"""

        Imagine a bale of unusually thick recycled paper reaches the pulper. Everything
        downstream of it is a little thicker than usual, including the stock arriving at
        Step 9. If nobody adjusts anything, the paper machine receives stock above
        3.0 percent and the sheet suffers. Somebody — or something — has to notice and add
        more dilution water. That noticing-and-correcting, repeated continuously, is
        <span style='color:#F8FAFC;font-weight:700'>feedback control</span>:

        1. A <span style='color:#F8FAFC;font-weight:700'>sensor</span> measures the consistency of the mixed stock.
        2. A <span style='color:#F8FAFC;font-weight:700'>controller</span> compares the measurement with the desired value, the <span style='color:#F8FAFC;font-weight:700'>setpoint</span>
           (3.0 percent). The difference is the <span style='color:#F8FAFC;font-weight:700'>error</span>.
        3. The controller moves the <span style='color:#F8FAFC;font-weight:700'>manipulated variable</span> — here, the dilution-water
           flow, by opening or closing the water valve.
        4. The changed water flow changes the consistency — and the sensor measures again.
           The loop never stops.

        A loop like this is called <span style='color:#F8FAFC;font-weight:700'>closed loop</span>, because the measurement travels back
        (feedback) to influence the action. Running the valve at a fixed position with no
        measurement is <span style='color:#F8FAFC;font-weight:700'>open loop</span> — simple, but blind to every disturbance. A
        <span style='color:#F8FAFC;font-weight:700'>disturbance</span> is any change the controller did not cause: a thicker bale, a change
        in stock flow, a surge in demand from the paper machine.

        <span style='color:#F8FAFC;font-weight:700'>Manual first, then automatic.</span> In the simulator you will first *be* the controller:
        manual mode gives you the valve and nothing else, and you will feel how long the
        process takes to answer — that delay is the heart of process dynamics. Only then does
        it make sense to hand the job to an automatic controller and tune it.
        """
    )

    def _key_terms_box(terms):
        _rows = "".join(
            f"<p style='margin:0 0 9px;color:#CBD5E1'><strong style='color:#22C55E'>{_t}</strong>"
            f" \u2014 {_d}</p>"
            for _t, _d in terms
        )
        return mo.Html(
            "<div style='background:#1E293B;border:1px solid #334155;"
            "border-top:6px solid #22C55E;border-radius:10px;padding:16px 18px'>"
            "<div style='color:#22C55E;font-weight:800;font-size:1.08em;"
            "margin-bottom:10px'>Key terms</div>"
            f"{_rows}</div>"
        )

    glossary1_box = _key_terms_box(
        [
            ("Consistency", "the percentage of fibre by weight in the stock."),
            ("Stock / slurry", "the mixture of fibre and water flowing through the mill."),
            ("Fibre", "the tiny strands of cellulose that paper is made from."),
            ("Dilution", "adding water to stock in order to lower its consistency."),
        ]
    )
    glossary2_box = _key_terms_box(
        [
            ("Setpoint", "the value you want: 3.0 percent consistency."),
            ("Measured value", "what the sensor reports. The controller only ever sees this."),
            ("Error", "setpoint minus measured value."),
            ("Controlled variable", "the quantity being held at its setpoint: consistency."),
            ("Manipulated variable", "the quantity the controller adjusts: dilution-water flow."),
            ("Disturbance", "an outside change that pushes the controlled variable off target."),
            ("Feedback", "using the measurement of the result to decide the next action."),
        ]
    )

    model_md = mo.md(
        r"""

        We model only the highlighted step: thick stock from the chest is diluted with water
        and mixed, and the mixed consistency is controlled to the setpoint. The pulper's
        14 percent and the cleaning stages are context from the diagram; the modelled unit is
        fed at about 8 percent from the thickener and chest, and controlled to 3.0 percent.

        ### Variables

        | Symbol | Meaning | Units | Starting value |
        |---|---|---|---|
        | $C_{in}$ | Consistency of thick stock entering the dilution step | percent | 8.0 |
        | $C$ | Consistency in, and leaving, the chest (perfect mixing) | percent | 3.0 (the setpoint) |
        | $C_{meas}$ | Measured consistency — delayed and noisy | percent | — |
        | $C_{sp}$ | Consistency setpoint | percent | 3.0 |
        | $F_s$ | Thick-stock flow into the dilution step | litres per minute | 100 |
        | $F_w$ | Dilution-water flow — the manipulated variable | litres per minute | 166.7 (worked out below) |
        | $F_{out}$ | Flow out of the chest toward the machine chest | litres per minute | 266.7 |
        | $V$ | Stock volume in the chest | litres | 2,000 |
        | $\theta$ | Dead time — transport plus sensor delay | minutes | 0.5 |
        | $\sigma$ | Measurement noise size (standard deviation) | percentage points | 0.03 |
        | $e$ | Error — setpoint minus measured value | percentage points | — |

        ### Assumptions

        1. <span style='color:#F8FAFC;font-weight:700'>Perfect mixing</span> in the chest: one consistency, $C$, everywhere, and the outlet
           consistency equals the chest consistency.
        2. Dilution water contains <span style='color:#F8FAFC;font-weight:700'>no fibre</span> (0 percent consistency).
        3. Density is constant, so balances can be written with volumetric flows.
        4. The chest <span style='color:#F8FAFC;font-weight:700'>level is free to change</span>: the volume changes whenever total inflow
           differs from outflow. Outflow is a fixed downstream demand in this model.
        5. The sensor measures the true consistency only after a <span style='color:#F8FAFC;font-weight:700'>dead time</span> $\theta$, and
           adds random <span style='color:#F8FAFC;font-weight:700'>noise</span> of size $\sigma$. The controller sees only the measurement.
        6. The valve is linear and fast compared with the chest: valve percentage maps
           directly onto water flow between 0 and 350 litres per minute.
        7. Temperature, fibre quality, and chemistry do not change during a run.

        ### The steady state first — how much water does 3.0 percent need?

        Water adds flow but no fibre, so at steady state the fibre entering in the thick
        stock must equal the fibre leaving in the diluted stock:

        $$C = \frac{F_s \, C_{in}}{F_s + F_w}$$

        Solving for the water flow with $F_s = 100$ litres per minute, $C_{in} = 8$ percent,
        and $C = 3.0$ percent:

        $$F_w = F_s \, \frac{C_{in} - C}{C} = 100 \times \frac{8 - 3}{3} \approx 166.7 \text{ litres per minute}$$

        Every simulation run starts exactly here, at steady state — until the event at
        5 minutes disturbs it.

        ### The dynamic equations — what happens away from steady state

        In words first: *the level rises when more flows in than out, and the consistency
        moves toward the consistency of what is flowing in, at a speed set by how much stock
        is already in the chest.*

        Total balance (the volume, and therefore the level):

        $$\frac{dV}{dt} = F_s + F_w - F_{out}$$

        Fibre balance (perfect mixing):

        $$\frac{d(VC)}{dt} = F_s C_{in} - F_{out} C$$

        Expanding the left-hand side and using the total balance gives the form the code
        integrates, one small time step at a time:

        $$\frac{dC}{dt} = \frac{F_s (C_{in} - C) - F_w C}{V}$$

        Three lessons are hiding in that one equation:

        - Water appears only as $-F_w C$: adding water cannot add fibre, it can only dilute
          what is there. More water always means lower consistency — the process gain is
          <span style='color:#F8FAFC;font-weight:700'>negative</span>, so the controller must act in reverse: when the stock is too thick
          (error negative), it must open the water valve *more*.
        - $V$ is in the denominator: <span style='color:#F8FAFC;font-weight:700'>a fuller chest responds more slowly.</span> Letting the
          level change is not a detail — it changes the speed of the process itself.
        - Set both derivatives to zero and you get back the steady-state dilution equation
          above. The dynamic model and the steady-state model agree, as they must.

        The measurement the controller actually receives:

        $$C_{meas}(t) = C(t - \theta) + \text{noise}(\sigma)$$

        ### The controller

        The controller compares the measurement with the setpoint and computes the water
        flow. Because the process gain is negative, it is clearest to write it acting on
        $u = -e = C_{meas} - C_{sp}$, which is positive exactly when the stock is too thick
        and more water is needed:

        $$F_w = F_{w,bias} + K_c \left[ u + \frac{1}{\tau_i} \int u \, dt + \tau_d \frac{dC_{meas}}{dt} \right]$$

        - <span style='color:#F8FAFC;font-weight:700'>Proportional action</span> ($K_c u$) reacts to the present error. Alone, it leaves a
          permanent offset, because a lasting change in water flow needs a lasting error to
          hold it.
        - <span style='color:#F8FAFC;font-weight:700'>Integral action</span> (the $\tau_i$ term — $\tau_i$ is the reset time; the code calls it `Ti`) keeps adjusting while any error remains, and
          so removes the offset — but it can overshoot, and it must be paused while the valve
          is saturated (<span style='color:#F8FAFC;font-weight:700'>anti-windup</span>), or it stores up a large correction and releases it
          all at once.
        - <span style='color:#F8FAFC;font-weight:700'>Derivative action</span> (the $\tau_d$ term; the code calls it `Td`) reacts to how fast the measurement is
          moving. It acts on the measurement, not the error, so a setpoint step does not
          cause a sudden kick — but it amplifies measurement noise, which the simulator
          will demonstrate.
        """
    )

    sim_intro = mo.md(
        """

        Every run lasts 60 minutes of process time and starts at steady state at the
        setpoint. At <span style='color:#F8FAFC;font-weight:700'>5 minutes</span>, the event you choose below happens — a setpoint change,
        a bad bale, a clean batch, or a demand surge from downstream.

        <span style='color:#F8FAFC;font-weight:700'>Start in Manual mode.</span> Move the valve yourself and watch how long you wait between
        moving it and seeing the measured consistency respond. That wait — mixing in a large
        chest plus dead time — is why this loop needs a properly tuned automatic controller.
        Then switch to Automatic and compare proportional-only control with proportional plus
        integral control on the bad-bale scenario: the difference is the steady-state error.
        The sidebar only shows the controls that apply to the mode you are in.
        """
    )

    results_intro = mo.md(
        """

        Three plots share the same time axis. The first shows the consistency: the true value
        (green), what the sensor reports (thin grey — delayed and noisy, and the only thing
        the controller ever sees), and the setpoint (amber dashed). The second shows the
        dilution-water flow the controller commanded. The third shows the chest volume,
        because a changing volume means a changing process speed. Under the plots, four
        performance measures are computed live for the current run.
        """
    )

    summary_md = mo.md(
        """

        - <span style='color:#F8FAFC;font-weight:700'>Consistency</span> is the percentage of fibre by weight in the stock. A recycled line
          starts near 14 percent at the pulper because thick stock pulps well, and must finish
          at a steady 3.0 percent because that is what the paper machine can turn into good paper.
        - Every step before dilution control exists to remove something (contaminants, water,
          variability). The dilution step at the stock chest is where <span style='color:#F8FAFC;font-weight:700'>control</span> happens:
          a sensor measures the mixed consistency, a controller compares it with the setpoint,
          and a valve adjusts the dilution water. That is feedback.
        - The process does not answer instantly. Mixing in a large chest makes it slow
          (and a fuller chest makes it slower), dead time makes the controller act on old
          information, and noise makes the measurement fuzzy. Those three facts — lag, dead
          time, noise — are process dynamics.
        - Proportional control alone leaves an offset. Integral action removes the offset but
          can overshoot and can wind up when the valve saturates. Derivative action anticipates,
          but amplifies noise. Choosing and tuning among them is the engineering judgement
          the Practice tab tests — against failures that really happen in mills.

        *Next: the Practice tab (What Can Go Wrong), and then the Code \u2194 Concepts tab, where every
        formula from the Dynamics & Control tab is matched to the code that computes it.*
        """
    )

    def _group_heading(text):
        return mo.Html(
            "<div style='color:#E2E8F0;font-weight:800;font-size:0.95em;"
            "letter-spacing:1px;text-transform:uppercase;"
            "border-bottom:2px solid #10B981;padding-bottom:4px;"
            f"margin:14px 0 2px'>{text}</div>"
        )

    # Conditional controls: only the controls that apply to the current
    # mode and controller type are shown (Gemini critique, Nov 30).
    _side_items = [
        mo.Html(
            "<div style='color:#E2E8F0;font-weight:800;font-size:1.15em'>Controls</div>"
            "<div style='color:#94A3B8;font-size:0.92em'>Move a slider and watch the "
            "plots beside it change.</div>"
        ),
        _group_heading("Presets"),
        preset_box,
        _group_heading("Mode"),
        mode_radio, csp_slider,
    ]
    if mode_radio.value == "Manual":
        _side_items.append(valve_slider)
        _fw_ss = (float(fs_slider.value)
                  * (float(cin_slider.value) - float(csp_slider.value))
                  / float(csp_slider.value))
        _side_items.append(mo.Html(
            "<div style='color:#94A3B8;font-size:0.9em'>Steady-state valve opening for "
            "the current inputs: <span style='color:#F8FAFC;font-weight:700'>"
            f"{_fw_ss / 350 * 100:.1f}%</span> ({_fw_ss:.1f} litres per minute of water). "
            "Set the valve there to start the run exactly at steady state.</div>"
        ))
    else:
        _side_items += [
            _group_heading("Controller tuning"),
            controller_dropdown, kc_slider,
        ]
        if controller_dropdown.value != "Proportional only":
            _side_items.append(ti_slider)
        if controller_dropdown.value == "Proportional + Integral + Derivative":
            _side_items.append(td_slider)
    _side_items += [
        _group_heading("Disturbance"),
        scenario_dropdown, cin_slider, fs_slider,
        _group_heading("Process"),
        theta_slider, sigma_slider, v0_slider,
    ]
    sidebar = mo.vstack(_side_items)

    def _banner(num, title, sub=""):
        return mo.Html(
            "<div style='background:#111E33;border-radius:8px;padding:12px 18px;"
            "margin:22px 0 6px;display:flex;align-items:center;gap:16px'>"
            f"<div style='color:#5EEAD4;font-size:2em;font-weight:800;line-height:1'>{num}</div>"
            f"<div><div style='color:white;font-size:1.3em;font-weight:700'>{title}</div>"
            f"<div style='color:#CBD5E1;font-size:0.92em'>{sub}</div></div></div>"
        )

    key_idea_html = mo.Html(
        "<div style='border-left:6px solid #10B981;background:#0B2420;border-radius:8px;"
        "padding:12px 18px;color:#E2E8F0;flex:1 1 300px'><strong>Key idea:</strong> thick stock "
        "pulps and stores well, but only thin, steady stock makes good paper. The whole line "
        "exists to go from about 14 percent down to a held 3.0 percent.</div>"
    )
    numbers_html = mo.Html(
        "<div style='border-left:6px solid #2DD4BF;background:#1E293B;border-radius:8px;"
        "padding:12px 18px;color:#E2E8F0;flex:1 1 300px'><strong>By the numbers:</strong> at the "
        "starting point of the model, 100 litres per minute of 8 percent stock needs about "
        "167 litres per minute of dilution water to become 3.0 percent stock. Section 4, on the Dynamics & Control tab, shows "
        "where that number comes from.</div>"
    )
    learn_callout = mo.Html(
        "<div style='border:2px solid #10B981;border-radius:10px;padding:18px 22px;"
        "background:#1E293B;color:#E2E8F0;margin-top:20px'>"
        "<div style='font-size:1.2em;font-weight:800;margin-bottom:4px'>You have the whole picture \u2014 now run it</div>"
        "Open the <strong>Simulate</strong> tab at the top of this page. Start in Manual mode "
        "and try to hold 3.0 percent yourself after the 5-minute event; you will feel the lag "
        "and the dead time that Sections 3 and 4 described. Then hand the valve to the "
        "automatic controller and tune it.</div>"
    )
    process_callout = mo.Html(
        "<div style='border:2px solid #2DD4BF;border-radius:10px;padding:18px 22px;"
        "background:#1E293B;color:#E2E8F0;margin-top:20px'>"
        "<div style='font-size:1.2em;font-weight:800;margin-bottom:4px'>Next: Dynamics &amp; Control</div>"
        "You have seen what the mill does, step by step. The next tab, "
        "<strong>Dynamics &amp; Control</strong>, asks why holding 3.0 percent is hard: the stock "
        "answers slowly, the sensor reports late and noisily, and something has to keep correcting "
        "the water valve. It starts with feedback, then builds the simple model the simulator runs.</div>"
    )
    dyn_banner = mo.Html(
        "<div style='background:linear-gradient(120deg,#0B1220 0%,#0C2B26 60%,#065F46 100%);"
        "padding:26px 28px;border-radius:12px;color:white'>"
        "<h1 style='color:white;margin:0;font-size:2.1em;font-weight:800'>Dynamics &amp; Control</h1>"
        "<p style='color:#CBD5E1;margin:8px 0 0 0;font-size:1.08em'>Why the stock fights back "
        "\u2014 and how feedback tames it. First the idea of feedback, then the model that puts "
        "numbers on it.</p></div>"
    )
    sim_banner = mo.Html(
        "<div style='background:linear-gradient(120deg,#0B1220 0%,#0C2B26 60%,#065F46 100%);"
        "padding:26px 28px;border-radius:12px;color:white'>"
        "<h1 style='color:white;margin:0;font-size:2.1em;font-weight:800'>Simulate \u2014 Run the Loop Yourself</h1>"
        "<p style='color:#CBD5E1;margin:8px 0 0 0;font-size:1.08em'>You are the operator of the "
        "Step 9 dilution loop from the Learn the Process tab. Every run starts at a steady 3.0 percent, "
        "and something happens at 5 minutes. Your job: keep the consistency at the setpoint.</p></div>"
    )

    tab_process = mo.vstack(
        [
            header_hero, header_intro,
            _banner("1", "What is consistency?", "The one property this whole site is about"),
            mo.hstack([primer1, glossary1_box], widths=[2, 1]),
            mo.hstack([key_idea_html, numbers_html], widths="equal"),
            _banner("2", "Process overview \u2014 the recycled fibre line", "Click a step: the diagram and the explanation move together"),
            diagram_intro, step_radio, mo.Html(flow_html), mo.Html(detail_html),
            overview_md, mo.Html(takeaway_html),
            process_callout,
        ]
    )

    pid_md = mo.md(
        """
        ### The Step 9 loop, drawn as a piping and instrumentation diagram

        The same loop the simulator runs, drawn the way a mill engineer would sketch it.
        Follow the dashed cyan line: the transmitter (CT) reports the consistency to
        the controller (CIC), and the controller moves the water valve (FCV). The amber
        arrow is the setpoint Csp entering the controller, where it is compared with
        the measurement — the + and &#8722; signs at the CIC: e = Csp &#8722; Cmeas. The pipe
        carries the outflow Fout at the chest consistency C(t); by the time that stock
        reaches the transmitter it is C(t \u2212 \u03b8) \u2014 the gap between the chest and the
        transmitter is the dead time \u03b8, stock travelling down the pipe \u2014 and the
        chest volume V is what makes the response slow.
        """
    )
    pid_html = (
        "<div style='border:1px solid #334155;border-radius:10px;background:#0F172A;padding:10px'>"
        "<svg viewBox='0 0 760 300' width='100%' font-family='sans-serif'>"
        # thick stock in
        "<text x='8' y='140' fill='#E2E8F0' font-size='13' font-weight='700'>Thick stock</text>"
        "<text x='8' y='160' fill='#94A3B8' font-size='12'>Fs, Cin &#8776; 8%</text>"
        "<line x1='105' y1='150' x2='245' y2='150' stroke='#22C55E' stroke-width='3'/>"
        "<polygon points='245,150 233,144 233,156' fill='#22C55E'/>"
        # chest
        "<rect x='250' y='90' width='180' height='120' rx='10' fill='#0B2420' stroke='#22C55E' stroke-width='2'/>"
        "<text x='340' y='122' fill='#F8FAFC' font-size='14' font-weight='700' text-anchor='middle'>Stock chest</text>"
        "<text x='340' y='148' fill='#E2E8F0' font-size='12' text-anchor='middle'>V \u2014 volume (litres)</text>"
        "<text x='340' y='170' fill='#E2E8F0' font-size='12' text-anchor='middle'>C \u2014 consistency</text>"
        "<text x='340' y='192' fill='#94A3B8' font-size='11' text-anchor='middle'>perfectly mixed</text>"
        # agitator
        "<line x1='290' y1='90' x2='290' y2='58' stroke='#94A3B8' stroke-width='2'/>"
        "<rect x='276' y='42' width='28' height='16' rx='3' fill='#1E293B' stroke='#94A3B8'/>"
        "<text x='290' y='34' fill='#94A3B8' font-size='11' text-anchor='middle'>agitator</text>"
        # dilution water + valve
        "<text x='400' y='20' fill='#22D3EE' font-size='13' font-weight='700' text-anchor='middle'>Dilution water, Fw</text>"
        "<line x1='400' y1='26' x2='400' y2='88' stroke='#22D3EE' stroke-width='3'/>"
        "<polygon points='388,48 412,48 400,60' fill='#0F172A' stroke='#22D3EE' stroke-width='2'/>"
        "<polygon points='388,72 412,72 400,60' fill='#0F172A' stroke='#22D3EE' stroke-width='2'/>"
        "<text x='420' y='82' fill='#22D3EE' font-size='12' font-weight='700'>FCV</text>"
        # outlet to machine chest
        "<line x1='430' y1='170' x2='742' y2='170' stroke='#22C55E' stroke-width='3'/>"
        "<polygon points='742,170 730,164 730,176' fill='#22C55E'/>"
        "<text x='498' y='156' fill='#94A3B8' font-size='11' text-anchor='middle'>Fout, C(t)</text>"
        "<text x='742' y='196' fill='#E2E8F0' font-size='12' text-anchor='end'>to machine chest \u2014 3.0%</text>"
        # dead time bracket
        "<line x1='452' y1='188' x2='580' y2='188' stroke='#F59E0B' stroke-width='1.5' stroke-dasharray='5 4'/>"
        "<text x='516' y='208' fill='#F59E0B' font-size='12' text-anchor='middle'>&#952; &#8212; dead time (pipe travel)</text>"
        # CT on the outlet line
        "<circle cx='600' cy='170' r='17' fill='#1E293B' stroke='#22D3EE' stroke-width='2'/>"
        "<text x='600' y='175' fill='#F8FAFC' font-size='12' font-weight='700' text-anchor='middle'>CT</text>"
        "<text x='600' y='228' fill='#94A3B8' font-size='11' text-anchor='middle'>consistency transmitter</text>"
        "<text x='600' y='244' fill='#94A3B8' font-size='11' text-anchor='middle'>(reads C(t &#8722; &#952;))</text>"
        # CIC controller
        "<circle cx='600' cy='58' r='21' fill='#1E293B' stroke='#22D3EE' stroke-width='2'/>"
        "<text x='600' y='63' fill='#F8FAFC' font-size='12' font-weight='700' text-anchor='middle'>CIC</text>"
        "<text x='600' y='16' fill='#94A3B8' font-size='11' text-anchor='middle'>controller</text>"
        "<line x1='714' y1='24' x2='628' y2='46' stroke='#F59E0B' stroke-width='2'/>"
        "<polygon points='626,47 638,44 630,36' fill='#F59E0B'/>"
        "<text x='706' y='14' fill='#F59E0B' font-size='12' font-weight='700' text-anchor='middle'>Csp = 3.0%</text>"
        "<text x='634' y='38' fill='#F59E0B' font-size='15' font-weight='700'>+</text>"
        "<text x='610' y='104' fill='#22D3EE' font-size='15' font-weight='700'>&#8722;</text>"
        # feedback dashed lines
        "<line x1='600' y1='153' x2='600' y2='82' stroke='#22D3EE' stroke-width='2' stroke-dasharray='6 4'/>"
        "<line x1='579' y1='58' x2='404' y2='58' stroke='#22D3EE' stroke-width='2' stroke-dasharray='6 4'/>"
        "<text x='492' y='50' fill='#22D3EE' font-size='11' text-anchor='middle'>signal to valve</text>"
        "<text x='612' y='120' fill='#22D3EE' font-size='11'>measured C</text>"
        "</svg></div>"
    )

    block_md = mo.md(
        """
        ### The same loop as a block diagram — the class picture

        The piping diagram above shows hardware; this is the same loop drawn the way
        control theory writes it. The setpoint is compared with the measurement at the
        summing junction (note the + and −, the same signs now drawn on the piping
        diagram), the controller $G_c$ acts on the error, the valve $G_v$ delivers the
        water, the chest $G_p$ responds, and the measurement $G_m$ — transmitter plus
        pipe dead time — closes the loop. Bale-to-bale changes in the incoming stock
        enter as a disturbance through $G_d$.
        """
    )
    block_html = (
        "<div style='border:1px solid #334155;border-radius:10px;background:#0F172A;padding:10px'>"
        "<svg viewBox='0 0 760 250' width='100%' font-family='sans-serif'>"
        "<text x='6' y='76' fill='#F8FAFC' font-size='13' font-weight='700'>Csp(s)</text>"
        "<text x='6' y='93' fill='#94A3B8' font-size='10.5'>setpoint</text>"
        "<line x1='50' y1='80' x2='84' y2='80' stroke='#E2E8F0' stroke-width='2'/>"
        "<polygon points='86,80 76,75 76,85' fill='#E2E8F0'/>"
        "<circle cx='98' cy='80' r='12' fill='#1E293B' stroke='#22D3EE' stroke-width='2'/>"
        "<text x='90' y='66' fill='#22D3EE' font-size='13' font-weight='700'>+</text>"
        "<text x='88' y='114' fill='#22D3EE' font-size='13' font-weight='700'>&#8722;</text>"
        "<text x='122' y='70' fill='#94A3B8' font-size='11'>e(s)</text>"
        "<line x1='110' y1='80' x2='146' y2='80' stroke='#E2E8F0' stroke-width='2'/>"
        "<polygon points='148,80 138,75 138,85' fill='#E2E8F0'/>"
        "<rect x='148' y='50' width='176' height='58' rx='8' fill='#0B1220' stroke='#22D3EE' stroke-width='2'/>"
        "<text x='236' y='72' fill='#F8FAFC' font-size='12.5' font-weight='700' text-anchor='middle'>Gc(s) &#8212; controller</text>"
        "<text x='236' y='94' fill='#22D3EE' font-size='11.5' text-anchor='middle'>Kc ( 1 + 1/(&#964;i s) + &#964;d s )</text>"
        "<line x1='324' y1='80' x2='350' y2='80' stroke='#E2E8F0' stroke-width='2'/>"
        "<polygon points='352,80 342,75 342,85' fill='#E2E8F0'/>"
        "<rect x='352' y='50' width='104' height='58' rx='8' fill='#0B1220' stroke='#22D3EE' stroke-width='2'/>"
        "<text x='404' y='72' fill='#F8FAFC' font-size='12.5' font-weight='700' text-anchor='middle'>Gv(s) = 1</text>"
        "<text x='404' y='94' fill='#94A3B8' font-size='10.5' text-anchor='middle'>valve &#8212; fast, linear</text>"
        "<text x='470' y='40' fill='#94A3B8' font-size='11' text-anchor='middle'>Fw&#8242;(s)</text>"
        "<line x1='456' y1='80' x2='482' y2='80' stroke='#E2E8F0' stroke-width='2'/>"
        "<polygon points='484,80 474,75 474,85' fill='#E2E8F0'/>"
        "<rect x='484' y='50' width='150' height='58' rx='8' fill='#0B1220' stroke='#22C55E' stroke-width='2'/>"
        "<text x='559' y='72' fill='#F8FAFC' font-size='12.5' font-weight='700' text-anchor='middle'>Gp(s) &#8212; chest</text>"
        "<text x='559' y='94' fill='#22C55E' font-size='11.5' text-anchor='middle'>Kp / (&#964;s + 1)</text>"
        "<text x='559' y='16' fill='#F8FAFC' font-size='12' font-weight='700' text-anchor='middle'>Cin&#8242;(s)</text>"
        "<line x1='559' y1='22' x2='559' y2='46' stroke='#F87171' stroke-width='2'/>"
        "<polygon points='559,48 554,38 564,38' fill='#F87171'/>"
        "<text x='569' y='40' fill='#94A3B8' font-size='10.5'>Gd(s) = 0.375 / (&#964;s + 1)</text>"
        "<line x1='634' y1='80' x2='710' y2='80' stroke='#22C55E' stroke-width='2.5'/>"
        "<polygon points='712,80 702,75 702,85' fill='#22C55E'/>"
        "<text x='726' y='76' fill='#F8FAFC' font-size='13' font-weight='700' text-anchor='middle'>C(s)</text>"
        "<text x='726' y='93' fill='#94A3B8' font-size='10.5' text-anchor='middle'>consistency</text>"
        "<line x1='700' y1='80' x2='700' y2='178' stroke='#22D3EE' stroke-width='2'/>"
        "<line x1='700' y1='178' x2='518' y2='178' stroke='#22D3EE' stroke-width='2'/>"
        "<rect x='282' y='150' width='236' height='56' rx='8' fill='#0B1220' stroke='#22D3EE' stroke-width='2'/>"
        "<text x='400' y='172' fill='#F8FAFC' font-size='12.5' font-weight='700' text-anchor='middle'>Gm(s) = e^(&#8722;&#952;s)</text>"
        "<text x='400' y='194' fill='#94A3B8' font-size='10.5' text-anchor='middle'>transmitter + pipe dead time</text>"
        "<line x1='282' y1='178' x2='98' y2='178' stroke='#22D3EE' stroke-width='2'/>"
        "<line x1='98' y1='178' x2='98' y2='96' stroke='#22D3EE' stroke-width='2'/>"
        "<polygon points='98,92 93,102 103,102' fill='#22D3EE'/>"
        "<text x='640' y='168' fill='#94A3B8' font-size='11' text-anchor='middle'>Cmeas(s)</text>"
        "</svg></div>"
    )

    class_md = mo.md(
        r"""
        ### From the nonlinear model to transfer functions — the class connection

        Everything above is in the time domain, and the simulator integrates the *exact
        nonlinear* equations — nonlinear because of the product $F_w C$ and the division
        by $V$. The transfer-function machinery of the course starts by *linearizing*
        those equations around the operating point. This short section makes that bridge
        explicit; it is the same loop, in the language of the lectures.

        **Linearization and deviation variables.** At steady state the fibre balance reads

        $$0 = F_s (C_{in} - \bar{C}) - \bar{F}_w \bar{C}$$

        A first-order Taylor expansion around the operating point
        ($\bar{C} = 3.0$ percent, $\bar{F}_w = 166.7$ litres per minute, $\bar{V} = 2000$ litres),
        written in deviation variables $C' = C - \bar{C}$, $F_w' = F_w - \bar{F}_w$,
        $C_{in}' = C_{in} - \bar{C}_{in}$ (deviation variables are why initial conditions
        become zero), gives a linear first-order model for the chest at constant volume:

        $$\tau \frac{dC'}{dt} + C' = K_p F_w' + K_d C_{in}'$$

        **The process transfer function (first-order plus dead time).** Taking Laplace
        transforms, the chest alone is first-order, and the measurement adds the dead
        time — together, the first-order-plus-time-delay (FOPTD) form:

        $$G_p(s) = \frac{C'(s)}{F_w'(s)} = \frac{K_p}{\tau s + 1}, \qquad G_m(s) = e^{-\theta s}, \qquad G_p(s) G_m(s) = \frac{K_p e^{-\theta s}}{\tau s + 1}$$

        with numbers for our operating point:

        - Time constant $\tau = \dfrac{\bar{V}}{F_s + \bar{F}_w} = \dfrac{2000}{266.7} \approx 7.5$ minutes.
          This is *why* a smaller chest is jumpier (Practice Question 5): halve the volume
          and you halve $\tau$, so the same tuning is suddenly too aggressive.
        - Process gain $K_p = -\dfrac{\bar{C}}{F_s + \bar{F}_w} \approx -0.01125$ percent per
          (litre per minute). The negative sign is the "process gain is negative" point from
          the model section, now with a number attached.
        - Disturbance gain $K_d = \dfrac{F_s}{F_s + \bar{F}_w} = 0.375$: a 1-point step in
          incoming consistency eventually moves the chest consistency by 0.375 points if
          the controller does nothing.

        **The closed loop.** With $G_c(s) = K_c \left(1 + \frac{1}{\tau_i s} + \tau_d s\right)$
        for the controller (the course writes the reset and derivative times $\tau_i$ and
        $\tau_d$; the simulator code calls the same quantities `Ti` and `Td`), $G_v(s) = 1$
        for the fast linear valve (Assumption 6), and the blocks above, the closed-loop
        transfer function is the standard form from the lectures and homework:

        $$\frac{C(s)}{C_{sp}(s)} = \frac{G_c G_v G_p}{1 + G_c G_v G_p G_m}, \qquad G_{OL} = G_c G_v G_p G_m$$

        **Why proportional-only leaves offset — the Final Value Theorem.** For a step
        change, the final value theorem gives the closed-loop gain at $s \to 0$. With
        proportional-only control, $G_c = K_c$, the loop settles at
        $\frac{K_c K_p}{1 + K_c K_p} \neq 1$ of the way — a permanent offset, exactly the
        −0.30 points the simulator shows. With integral action, $G_c$ contains
        $\frac{1}{\tau_i s}$, the open-loop gain grows without bound as $s \to 0$, the
        closed-loop ratio goes to 1, and the offset goes to zero.

        **Why dead time destabilizes — phase lag.** The measurement block at frequency
        $\omega$ is $G_m(j\omega) = e^{-j\theta\omega}$: its amplitude ratio is exactly 1
        (dead time does not shrink signals) but its phase lag $\phi = -\theta\omega$ grows
        without bound as frequency rises. Extra phase lag eats the phase margin, which is
        why doubling $\theta$ in the simulator turns a calm loop into an oscillating one —
        the frequency-domain view of "the controller is steering by old news."
        """
    )

    tab_dyn = mo.vstack(
        [
            dyn_banner,
            _banner("3", "Why control is needed \u2014 and what feedback control is", "Measure, compare, correct, repeat"),
            mo.hstack([primer2, glossary2_box], widths=[2, 1]),
            _banner("4", "The model", "Two balances, one measurement, one controller"),
            pid_md, mo.Html(pid_html),
            block_md, mo.Html(block_html),
            model_md,
            class_md,
            learn_callout,
        ]
    )

    results_main = mo.vstack(
        [
            _banner("6", "Results", "Three plots, four measures, one story"),
            results_intro, fig1, fig2, fig3,
            mo.md(metrics_md), mo.md(interpretation_md),
        ]
    )

    tab_sim = mo.vstack(
        [
            sim_banner,
            _banner("5", "Interactive simulator", "Manual first \u2014 feel the lag \u2014 then automatic"),
            sim_intro,
            mo.hstack([sidebar, results_main], widths=[2, 3], align="start"),
            _banner("7", "Summary \u2014 what you should now be able to explain", "If these feel clear, the Practice tab is next"),
            summary_md,
        ]
    )

    practice_intro = mo.md(
        """
        <div style="background:#111E33;padding:20px 24px;border-radius:10px;color:white">
        <h1 style="color:white;margin:0;font-size:2em;font-weight:800">Practice — What Can Go Wrong in a Real Mill</h1>
        <p style="color:#CBD5E1;margin:8px 0 0 0">Six short questions. Every one is a real mill failure, and every one is a control-systems problem underneath. Answers use full words, and feedback appears directly under each question as you answer it.</p>
        </div>
        """
    )
    # Each question gets its own framed box: a filled header bar with the
    # question number and topic, the radio, its feedback banner, and a
    # bottom cap — so the six questions read as separate cards.
    _q_topics = {
        "q1": "Sensor measurement",
        "q2": "Valve saturation and windup",
        "q3": "Disturbances",
        "q4": "Dead time",
        "q5": "Chest level and response speed",
        "q6": "Derivative action and noise",
    }

    def _q_block(_q, _qid, _num):
        _head = mo.Html(
            "<div style='background:#16233B;border:1px solid #334155;border-bottom:none;"
            "border-radius:10px 10px 0 0;padding:10px 16px;margin-top:24px'>"
            f"<span style='color:#5EEAD4;font-weight:800;letter-spacing:1px'>QUESTION {_num}</span>"
            f"<span style='color:#94A3B8'> &nbsp;\u00b7&nbsp; {_q_topics[_qid]}</span></div>"
        )
        _cap = mo.Html(
            "<div style='border:1px solid #334155;border-top:none;border-radius:0 0 10px 10px;"
            "height:8px;background:#0B1220'></div>"
        )
        _items = [_head, _q]
        if q_fb[_qid]:
            _items.append(mo.Html(q_fb[_qid]))
        _items.append(_cap)
        return mo.vstack(_items, gap=0.25)

    _tab2_items = [practice_intro]
    if quiz_score:
        _tab2_items.append(mo.md(quiz_score))
    _tab2_items += [
        _q_block(q1, "q1", 1), _q_block(q2, "q2", 2), _q_block(q3, "q3", 3),
        _q_block(q4, "q4", 4), _q_block(q5, "q5", 5), _q_block(q6, "q6", 6),
    ]
    if quiz_score:
        _tab2_items.append(mo.md(quiz_score))
    tab2 = mo.vstack(_tab2_items, gap=1.0)

    steady_code = (
        "# Starting condition: steady state at the setpoint (Dynamics & Control tab, section 4)\n"
        "# C = Fs * Cin / (Fs + Fw)  =>  Fw = Fs * (Cin - Csp) / Csp\n"
        "Fw_bias = Fs * (Cin_base - Csp) / Csp   # 100 * (8 - 3) / 3 = 166.7 L/min\n"
        "Fout_base = Fs + Fw_bias               # outflow = total inflow at steady state"
    )
    balances_code = (
        "# One integration step (Euler, dt = 0.05 min) — the two balances\n"
        "dV = Fs + Fw - Fout_t                  # total balance: dV/dt\n"
        "dC = (Fs * (Cin_t - C) - Fw * C) / V   # fibre balance: dC/dt, perfect mixing\n"
        "V = V + dV * DT\n"
        "C = C + dC * DT"
    )
    measure_code = (
        "# Measurement model: Cmeas(t) = C(t - theta) + noise(sigma)\n"
        "delay = int(round(theta / DT))         # dead time in time steps\n"
        "hist.append(C)                         # history buffer of true consistency\n"
        "delayed = hist[0]                      # the value from theta minutes ago\n"
        "Cmeas = max(0.0, delayed + noise[i])   # what the controller actually sees"
    )
    controller_code = (
        "# Controller acting on u = -e = Cmeas - Csp (positive = too thick)\n"
        "u = Cmeas - Csp_t\n"
        "Fw = (Fw_bias + Kc * u                      # proportional action\n"
        "      + Kc / Ti * int_u                     # integral action (PI and PID)\n"
        "      + Kc * Td * d_filt)                   # derivative on measurement (PID)\n"
        "# Anti-windup: the integral step is only accepted when the valve is\n"
        "# not saturated, or when u would bring it back out of saturation.\n"
        "Fw = clip(Fw, 0.0, 350.0)                   # valve limits, litres per minute"
    )
    metrics_code = (
        "# Performance measures (Simulate tab, section 6)\n"
        "iae = sum(abs(Csp - C)) * dt                # integral of absolute error\n"
        "sse = mean(Csp[-200:] - C[-200:])           # steady-state error, final 10 min\n"
        "# settling: last time the consistency is more than 0.1 points from the\n"
        "# setpoint after the event; overshoot: how far past the setpoint it went"
    )
    linear_code = (
        "# The linearized model at the operating point (Section 4, class connection)\n"
        "# Deviation variables: C' = C - 3.0, Fw' = Fw - 166.7, Cin' = Cin - 8.0\n"
        "tau = V_bar / (Fs + Fw_bar)        # 2000 / 266.7 = 7.5 min (time constant)\n"
        "Kp = -C_bar / (Fs + Fw_bar)        # -3.0 / 266.7 = -0.01125 %/(L/min)\n"
        "Kd = Fs / (Fs + Fw_bar)            # 100 / 266.7 = 0.375 (disturbance gain)\n"
        "# Gp(s) = Kp / (tau*s + 1)     Gm(s) = exp(-theta*s)\n"
        "# Together: the FOPTD form Kp * exp(-theta*s) / (tau*s + 1)"
    )

    concepts_md = mo.md(
        """
        <div style="background:#111E33;padding:20px 24px;border-radius:10px;color:white">
        <h1 style="color:white;margin:0;font-size:2em;font-weight:800">Code ↔ Concepts</h1>
        <p style="color:#CBD5E1;margin:8px 0 0 0">Every formula from the Dynamics & Control tab, matched to the code that computes it. The excerpts below are the actual logic of the simulator on the Simulate tab, shortened only by removing plotting and user-interface lines.</p>
        </div>

        ## Mapping table — concept, formula, code block

        | Concept (Dynamics & Control tab section) | Formula | Code block |
        |---|---|---|
        | Steady-state dilution (Section 4) | C = Fs × Cin / (Fs + Fw) | Block 1 — starting condition |
        | Total balance (Section 4) | dV/dt = Fs + Fw − Fout | Block 2 — the balances |
        | Fibre balance, perfect mixing (Section 4) | dC/dt = [Fs(Cin − C) − Fw × C] / V | Block 2 — the balances |
        | Measurement with dead time and noise (Section 4) | Cmeas(t) = C(t − θ) + noise(σ) | Block 3 — measurement model |
        | Error and reverse action (Sections 3–4) | e = Csp − Cmeas, controller acts on u = −e | Block 4 — the controller |
        | Proportional + integral + derivative action (Section 4) | Fw = Fw,bias + Kc [ u + (1/τi)∫u dt + τd dCmeas/dt ] | Block 4 — the controller |
        | Valve saturation and anti-windup (Section 4) | Fw limited to 0–350 litres per minute; integral pauses while saturated | Block 4 — the controller |
        | Performance measures (Section 6) | Overshoot, settling time, steady-state error, integral of absolute error | Block 5 — performance measures |
        | Linearization and deviation variables (Section 4, class connection) | τ dC′/dt + C′ = Kp Fw′ + Kd Cin′ | Block 6 — the linear model in numbers |
        | Process and measurement transfer functions (Section 4, class connection) | Gp(s) = Kp/(τs + 1), Gm(s) = e^(−θs) — together the FOPTD form | Block 6 — the linear model in numbers |
        | Closed-loop transfer function (Section 4, class connection) | C/Csp = GcGvGp / (1 + GcGvGpGm) | Block 6 — and Blocks 1–5 running together in the simulator |

        ### Block 1 — Starting condition
        <span style='color:#F8FAFC;font-weight:700'>Concept:</span> A run should start at steady state, so the only movement you see is caused by the event at 5 minutes.
        <span style='color:#F8FAFC;font-weight:700'>Formula:</span> C = Fs × Cin / (Fs + Fw), rearranged to give the water flow.
        <span style='color:#F8FAFC;font-weight:700'>Variables:</span> `Fw_bias` — the steady water flow (litres per minute); `Fs` — thick-stock flow; `Cin_base` — incoming consistency (percent); `Csp` — setpoint (percent).
        <span style='color:#F8FAFC;font-weight:700'>Try changing it:</span> In the simulator, set the incoming consistency to 6 percent and note the starting steady water flow printed under the results — it falls, because thinner incoming stock needs less dilution water.
        """
    )
    concepts_b2 = mo.md(
        """
        ### Block 2 — The balances
        <span style='color:#F8FAFC;font-weight:700'>Concept:</span> The whole process model is two bookkeeping rules: track the volume, and track the fibre. Perfect mixing means one consistency value describes the whole chest.
        <span style='color:#F8FAFC;font-weight:700'>Formula:</span> dV/dt = Fs + Fw − Fout, and dC/dt = [Fs(Cin − C) − Fw × C] / V.
        <span style='color:#F8FAFC;font-weight:700'>Variables:</span> `V` — chest volume (litres); `C` — chest consistency (percent); `Fw` — water flow (litres per minute); `DT` — the 0.05-minute integration step.
        <span style='color:#F8FAFC;font-weight:700'>Try changing it:</span> In the simulator, run the downstream-demand scenario and watch the volume plot fall while the consistency barely moves at first — the volume balance and the consistency balance are related, but they are not the same balance.

        """
    )
    concepts_b3 = mo.md(
        """
        ### Block 3 — Measurement model
        <span style='color:#F8FAFC;font-weight:700'>Concept:</span> The controller never sees the truth. It sees a delayed, noisy copy of it, stored in a history buffer whose length is the dead time.
        <span style='color:#F8FAFC;font-weight:700'>Formula:</span> Cmeas(t) = C(t − θ) + noise(σ).
        <span style='color:#F8FAFC;font-weight:700'>Variables:</span> `theta` — dead time (minutes); `sigma` — noise size (percentage points); `hist` — the buffer of past true values.
        <span style='color:#F8FAFC;font-weight:700'>Try changing it:</span> In the simulator, raise the dead time to 2.0 minutes with the tuning unchanged, and watch a well-behaved loop start to oscillate — the controller is steering by old news.

        """
    )
    concepts_b4 = mo.md(
        """
        ### Block 4 — The controller
        <span style='color:#F8FAFC;font-weight:700'>Concept:</span> Three kinds of reaction — to the present error (proportional), to the accumulated error (integral), and to the rate of change of the measurement (derivative) — summed around the steady-state bias flow, then limited by the physical valve.
        <span style='color:#F8FAFC;font-weight:700'>Formula:</span> Fw = Fw,bias + Kc [ u + (1/τi)∫u dt + τd dCmeas/dt ], with u = Cmeas − Csp.
        <span style='color:#F8FAFC;font-weight:700'>Variables:</span> `Kc` — controller gain (litres per minute per percentage point); `Ti` — integral (reset) time, written τi in the course notation (minutes); `Td` — derivative time, written τd (minutes); `int_u` — the accumulated integral of u.
        <span style='color:#F8FAFC;font-weight:700'>Try changing it:</span> In the simulator, run the bad-bale scenario with proportional-only control and note the steady-state error, then switch to proportional plus integral without touching the gain — the offset disappears, and only the integral term changed.

        """
    )
    concepts_b5 = mo.md(
        """
        ### Block 5 — Performance measures
        <span style='color:#F8FAFC;font-weight:700'>Concept:</span> A response is judged by numbers, not by eye: how far it overshot, how long it took to settle, what error remained, and how much total error accumulated.
        <span style='color:#F8FAFC;font-weight:700'>Formula:</span> Steady-state error is the mean of (setpoint − consistency) over the final 10 minutes; the integral of absolute error accumulates the absolute error at every step.
        <span style='color:#F8FAFC;font-weight:700'>Variables:</span> `iae` — integral of absolute error (percentage-point minutes); `sse` — steady-state error (percentage points).
        <span style='color:#F8FAFC;font-weight:700'>Try changing it:</span> In the simulator, double the controller gain on the bad-bale scenario and compare all four measures — faster settling usually arrives together with more overshoot, and the table makes the trade-off visible.
        """
    )
    concepts_b6 = mo.md(
        """
        ### Block 6 — The linear model in numbers
        <span style='color:#F8FAFC;font-weight:700'>Concept:</span> The class-connection subsection on the Dynamics & Control tab linearizes the exact nonlinear model around the operating point. There is no Laplace-transform code in the simulator — it integrates the nonlinear equations in the time domain (Blocks 1–5) — but the linear model's three numbers are computed from the same operating point the simulator starts from, and they predict how the simulator behaves.
        <span style='color:#F8FAFC;font-weight:700'>Formula:</span> τ = V̄ / (Fs + Fw̄) ≈ 7.5 minutes; Kp = −C̄ / (Fs + Fw̄) ≈ −0.01125 percent per (litre per minute); Kd = Fs / (Fs + Fw̄) = 0.375. Together with Gm(s) = e^(−θs), the process-plus-measurement path is the first-order-plus-time-delay form Kp e^(−θs) / (τs + 1), and the closed loop is C/Csp = GcGvGp / (1 + GcGvGpGm).
        <span style='color:#F8FAFC;font-weight:700'>Variables:</span> `V_bar`, `Fw_bar`, `C_bar` — the operating-point values (2000 litres, 166.7 litres per minute, 3.0 percent); `tau` — time constant (minutes); `Kp` — process gain; `Kd` — disturbance gain.
        <span style='color:#F8FAFC;font-weight:700'>Try changing it:</span> Halve the chest volume in the simulator (2000 to 1200 litres comes close) and the response speeds up — the linear model says τ falls in proportion. Then check the Final Value Theorem prediction against Block 5's numbers: proportional-only control settles with about −0.30 points of steady-state error, proportional plus integral with about zero.
        """
    )

    # The code excerpts are rendered as styled HTML, not mo.ui.code_editor:
    # the editor widget renders in an isolated container whose syntax theme
    # left the code text nearly invisible (pale on white) under the site's
    # dark theme. Inline styles are the reliable route — plain black code
    # on a white panel, with muted line numbers.
    import html as _html

    def _code_block(_code):
        _lines = []
        for _i, _line in enumerate(_code.split("\n"), start=1):
            _lines.append(
                "<div><span style='display:inline-block;width:2em;color:#94A3B8;"
                "text-align:right;margin-right:1em;user-select:none'>"
                f"{_i}</span>"
                "<span style='color:#000000;white-space:pre'>"
                f"{_html.escape(_line) if _line.strip() else '&nbsp;'}</span></div>"
            )
        return mo.Html(
            "<div style='background:#FFFFFF;border:1px solid #CBD5E1;border-radius:8px;"
            "padding:12px 16px;font-family:ui-monospace,Menlo,Consolas,monospace;"
            "font-size:13.5px;line-height:1.55;overflow-x:auto'>"
            + "".join(_lines) + "</div>"
        )

    tab3 = mo.vstack(
        [
            concepts_md,
            _code_block(steady_code),
            concepts_b2,
            _code_block(balances_code),
            concepts_b3,
            _code_block(measure_code),
            concepts_b4,
            _code_block(controller_code),
            concepts_b5,
            _code_block(metrics_code),
            concepts_b6,
            _code_block(linear_code),
        ]
    )

    # ------------------------------------------------------------------
    # "How This Was Built" tab — documents the AI project for grading:
    # tools used, how the work was split, landmark decisions, and what
    # went wrong and went well. Outline by Sadie; drafted with her.
    built_hero = mo.Html(
        "<div style='background:#111E33;padding:20px 24px;border-radius:10px;color:white'>"
        "<h1 style='color:white;margin:0;font-size:2em;font-weight:800'>How This Was Built</h1>"
        "<p style='color:#CBD5E1;margin:8px 0 0 0'>This website is an AI project. This page "
        "documents how it was planned, built, critiqued, and verified — which AI tools were "
        "used and how, how the work was split between people and AI, the decisions that "
        "shaped it, and what went wrong and went well along the way. A theme runs through "
        "all of it: the site was kept dedicated, at every step, to the theory taught in "
        "class.</p></div>"
    )
    video_html = mo.Html(
        "<div style='border:1px solid #334155;border-radius:10px;background:#0B1220;"
        "padding:20px 24px;margin-top:14px'>"
        "<div style='color:#F8FAFC;font-weight:800;font-size:1.15em'>"
        "Video presentation</div>"
        "<div style='color:#94A3B8;margin:6px 0 12px'>Watch the recorded presentation "
        "of this project on YouTube:</div>"
        "<iframe src='https://www.youtube.com/embed/nDKsIzcAELI' "
        "style='width:100%;aspect-ratio:16/9;border:0;border-radius:8px' "
        "title='Video presentation' allowfullscreen></iframe>"
        "<div style='margin-top:10px'><a href='https://youtu.be/nDKsIzcAELI' "
        "target='_blank' rel='noopener' style='color:#22D3EE'>"
        "Open the video on YouTube &#8599;</a></div></div>"
    )
    transcript_html = mo.Html(
        "<details style='margin-top:12px'>"
        "<summary style='list-style:none;cursor:pointer;background:#1E293B;"
        "color:#F8FAFC;font-weight:700;padding:12px 18px;border-radius:8px;"
        "border:1px solid #334155'>&#9654; Show video transcript</summary>"
        "<div style='max-height:420px;overflow-y:auto;background:#0B1220;"
        "border:1px solid #334155;border-radius:8px;padding:16px 20px;"
        "margin-top:8px;color:#CBD5E1;line-height:1.65'>"
        "<p style='margin:0 0 12px;color:#94A3B8;font-size:0.9em'>Transcript from "
        "YouTube's automatic captions, formatted into paragraphs. The presenters' "
        "names are corrected from the captions.</p>"
        "<p style='margin:0 0 12px'>Hi everyone. My name is Sadie and I'm here with Cherish. And today we're going to talk a little bit about something that um I'm pretty familiar with. So um I worked at a paper mill for three semesters. Um specifically a 100% recycled paper mill. So, I'm going to kind of take over here and show the website off and kind of explain things because I have more expertise in this and then Cherish will take over here at the end. Um, one of So, my main goal with this website was to kind of tackle a problem that we had at work. And so obviously consistency was a big part of our jobs, but another part of our jobs was training new operators and you new engineers to learn the process. So I figured I could use this as a way to teach um dynamics and control, but also um make it a little mock of like a project I would have at work to help um operators learn the site. So this is really a website that is supposed to be about learning and exploring. So that's why we start off here with the learning the process tab. So in a paper mill um consistency really is super important because it determines whether or not the paper actually forms. So um here is a little snippet learning about consistency. And then here we get to a process overview that will help the learner understand the process as a whole. So I'm going to go to one. And you notice here that step nine is in orange because that is where this controller element comes into play. But it doesn't mean all the other steps are not just as important because they help with the bigger picture. So I'm not going to go through all of this. It'd be kind of cool to mess around with. But you notice each section you go to, it explains you what this part of the mill does. And the big thing here is it tells you, it paints a picture of the consistency values throughout. So, we start off at really high consistency, lots of fiber thrown into the pulper. Uh, we go through a bunch of screening and cleaning processes, and then we get all the way down here to our dilution and consistency, which is going to take us, which is where we control with our um controllers. And the goal is to get the consistency down to 3%. And this website explains why. Because if it's too thick, the stock won't pump onto the sheet and it will make it uneven and cause breaks within the machine. But if it's too thin and the consistency is too low, the sheet won't form at all and then you're wasting fiber and um there's a lot of issues with water recovery. But anyway, so this is an interesting little um diagram to mess around with. And then this is kind of an overview recap of the rest of the diagram. Most importantly looking at how the consistency changes throughout the process.</p><p style='margin:0 0 12px'>But now in regards to this class, we can come over here to our dynamics and control section. And so this is going to go through um how we use controls to obviously manipulate that consistency. And so here's a little um diagram here where we have our thick stock going into our stock chest with an agitator. And we obviously we have a dilution water valve that is going to be controlled um from our um um control room. And so we're going to have sensors in here to detect the consistency values and um it's going to obviously be compared to the set point and it's going to loop and if our chest is reading our 3% consistency, it's going to continue down in the process. Um, I can tell you from working in a paper mill, uh, it's not always as simple as it sounds. It's very often that the sensors actually get plugged or, um, there's issues. And that's something this website talks about a little bit later where it's reading false consistency values. Um, and I actually spent a lot of my time on co-op calibrating multiple consistency sensors across the mill. So, in the real world, it's not always as cookie cutter as this. Um, and then I also wanted to add this little diagram here because this makes more sense in regards to what we had actually done in class. Um here we have our process with um uh yeah we have our process um and then obviously it goes through our transmitter or our measurement device. It goes it gets compared to the set point and then our goes to our controller which then controls the water valve so on and so forth. So yeah, so now we go through some of the theory. Um, perfect mixing, dilution water is pure, doesn't contain fiber, d constant density. Um, chest level is uh free to change. Um, sensor measures the true consist consistency only after the dead time. Um yeah, fixed temperatures, all these assumptions and then we just go through some of the theory. Um yeah, so that's really the big learning portion of this website. Um lots of cool things why dead time destabilizes phase lag. Um and just talking about proportional only offset um what the closed loop means process gain talking about our time constant and disturbance gain and disturbance is something important in this um process because realistically disturbance happens a lot. You get um inconsistent number of bales or quality of bales going into the pulpers. Um, so things change a lot in the actual process.</p><p style='margin:0 0 12px'>So going from there, I wanted the operators to be able to see how this works. And this is some this page is really cool to me because these are the exact types of graphs we would watch live on our computers at the mill. Um, or these same graphs were in our control room. Um, so I got to see these a lot while I was on co-op. So, this one is just comparing consistency versus time um in a specific tank. It's not really doesn't really matter here cuz there's so many tanks in the mill. Um and then this one is comparing our water flow with time. And we would use that a lot to see if there's any issues happening because if there is too much water flow happening, we know there's a problem. or if there's no water flow happening, but we're still seeing spikes, we know there's other problems going on in the mill. And then this is just a volume of the tank versus time, which we always need to know what's going on in the tank because we often had overflows. Um, so yeah, so we can come over here. We can put it in manual mode, automatic mode. We can change our set points. Really cool. And usually we want our set point to be 3%. We can change the controller type. Uh we have proportional only proportional integral or P. And so we can change our controller gains. And yeah, and here we're talking about these disturbances which um can happen at the mill. So say an operator changes set point randomly. um there's a bad bale that happened um or it's good, it's clean. All these different things we can change to manipulate. And my favorite part of this whole thing is you don't have to try to interpret it yourself cuz you can change whatever variables you want and come down here and it'll show you the results. So if you notice if I change this, the results change and it explains the results for you. So, I think it's just a good way to get people to understand what they're seeing when they're seeing these spikes um inconsistency. So, it to me this is very realistic um kind of display of how um process dynamics and controls is actually um inputed in a real process. Um yeah. And so another thing I thought would be cool cuz we did this a lot with our operator training is question and answer. So you can come over here and read the questions. So um this is a good one cuz I re I just talked about this. The consistency sensor slowly becomes coated with fiber and begins reading a 0.4 percentage point lower than the true consistency. So what is the controller going to do? Well, if the consistency is too low, it means it's too thin and then the dilution water is going to cut off. But actually, it's reading the wrong value. So, that means the consistency is actually really thick in the tank and that's really bad. So, um yeah. So, we'll go through. It'll tell you if you're right or wrong. Oh, good luck. Oh, okay. Got it wrong. is making fun of me. Carlos, yell at her. Oh goodness. Anyway, now here's the codes and concepts. Won't go through that. Just know it's there. And now I'm going to hand over the torch to Cherish on how we built this thing.</p><p style='margin:0'>Okay. So, how we split up this task. Sadie obviously has all the knowledge and real world experience of this. So she had the idea to make the website like this and what my role was to make sure that the equations and the variables are and everything related back to our course and I also went and checked after Muse made the website make sure that every piece of it all the moving parts were working correctly. One of the things that we really wanted to focus on was making sure that everything was in plain very user friendly for the beginning because she's made this with the intention to teach people and or she wanted this to be made with the intention to teach people. And the second thing that we focused on was like I said making sure all the moving parts were working correctly. One of the things that I noticed was that during the quiz portion, all of the correct answers were um in the first bubble box. So, we added a Muse randomizer to um the quiz to make sure that they were all in like random points. one. So the main thing that we did too with the AI was Muse was um generating all the code and after we generated the code and like it went into the Marimo notebook, we ended up going to Gemini to make sure everything was critiqued correctly and then we went and checked it ourselves. Um another so yeah that's how we made it. Some of the things that we learned using this doing this project is that clear instructions, short and clear instructions gave us way better results and explaining topics like linear linear linearization and proportional only offset. And this helps you understand the class better yourself. And we also learned not just to trust AI because it's confident. We you always need to go back and check on it to make sure that it's doing the correct things that you want it to do. Should I add anything else? I'm happy with it. Perfect. Thank you guys. Thanks for checking out our website. Peace out. Process dynamics and controls.</p>"
        "</div></details>"
    )
    tools_md = mo.md(
        """
        ### The AI tools — and how each was used

        - <span style='color:#F8FAFC;font-weight:700'>Grok (xAI) — where it started.</span> The first experiments were Bode
          diagrams built with Grok. The results did not fit what was wanted from the
          websites, so a switch was made before this project began.
        - <span style='color:#F8FAFC;font-weight:700'>Muse (Meta) — the planning and building partner.</span> All of the planning
          and implementation for this website (and the Bode site before it) was done with
          Muse, an AI agent named Bobby. Muse wrote every line of code, published
          each revision, and checked its own work on the live site after every change.
          The instructions given to it — the prompts — were the specification it built to.
        - <span style='color:#F8FAFC;font-weight:700'>Gemini (Google) — the critic.</span> Throughout the project, Gemini ran a
          continuous critique-and-improvement loop: three formal rounds of review
          (design and pedagogy; edge cases and polish; and alignment with the course's
          lecture notes and homework), whose recommendations were reviewed jointly and
          implemented by Muse.
        - <span style='color:#F8FAFC;font-weight:700'>The supporting stack (not AI):</span> Python with the Marimo framework —
          the whole app runs in the visitor's browser as WebAssembly — matplotlib for the
          plots, and GitHub with GitHub Actions and Pages for version control and hosting.
        """
    )
    split_html = mo.Html(
        "<div style='color:#F8FAFC;font-size:1.15em;font-weight:800;margin:18px 0 8px'>"
        "How the work was split</div>"
        "<div style='display:flex;gap:12px;flex-wrap:wrap'>"
        "<div style='background:#1E293B;border-radius:10px;padding:14px 18px;flex:1 1 220px'>"
        "<div style='color:#22C55E;font-weight:800'>Sadie — the champion</div>"
        "<div style='color:#CBD5E1;margin-top:4px'>Came up with the idea and drove the whole "
        "conversation with Muse: the requirements, the process knowledge, every design and "
        "content decision, and testing the site herself after each change.</div></div>"
        "<div style='background:#1E293B;border-radius:10px;padding:14px 18px;flex:1 1 220px'>"
        "<div style='color:#22C55E;font-weight:800'>Cherish — design supervision</div>"
        "<div style='color:#CBD5E1;margin-top:4px'>Sadie's partner supervised along the way, "
        "offering design suggestions and feedback as the site evolved.</div></div>"
        "<div style='background:#1E293B;border-radius:10px;padding:14px 18px;flex:1 1 220px'>"
        "<div style='color:#22D3EE;font-weight:800'>Muse — the builder</div>"
        "<div style='color:#CBD5E1;margin-top:4px'>Turned the plans into code, published "
        "more than twenty revisions, and verified each one on the live site in a real "
        "browser before reporting it done.</div></div>"
        "<div style='background:#1E293B;border-radius:10px;padding:14px 18px;flex:1 1 220px'>"
        "<div style='color:#22D3EE;font-weight:800'>Gemini — the critic</div>"
        "<div style='color:#CBD5E1;margin-top:4px'>Reviewed the site independently and "
        "proposed improvements — an outside check on the builder's work, with Sadie "
        "deciding what was accepted.</div></div>"
        "</div>"
    )
    decisions_md = mo.md(
        """
        ### Landmark decisions

        - <span style='color:#F8FAFC;font-weight:700'>Plan before building.</span> Every stage started as a written plan that
          was reviewed and approved before any code was written —
          including the model equations and the steady-state numbers, checked by hand
          (100 litres per minute of 8 percent stock needs about 166.7 litres per minute
          of water to make 3.0 percent).
        - <span style='color:#F8FAFC;font-weight:700'>Beginner-first.</span> The site assumes the reader knows nothing: plain
          words before symbols, full sentences in quiz answers instead of abbreviations,
          and the advanced class material kept in its own clearly labelled subsection.
        - <span style='color:#F8FAFC;font-weight:700'>A professional look, with colours that mean something.</span> Deliberately
          the opposite of the earlier pink Bode site: dark charcoal-navy, green for the
          process, cyan for control signals, amber for the target.
        - <span style='color:#F8FAFC;font-weight:700'>A simple but honest model.</span> Perfect mixing, but the chest level really
          changes — so students can discover for themselves that level changes the speed
          of response — with dead time and measurement noise in from the start.
        - <span style='color:#F8FAFC;font-weight:700'>Learning and doing, separated.</span> Reading, simulating, and practising each
          got their own section, with the simulator's controls beside its plots.
        - <span style='color:#F8FAFC;font-weight:700'>Practice through failure.</span> The quiz is built from real mill failures
          (sensor fouling, valve saturation, plugged lines) rather than definitions.
        - <span style='color:#F8FAFC;font-weight:700'>Match the course.</span> The final theory round aligned the site with the
          lectures: block diagrams in the Gc–Gv–Gp–Gm form, linearization and deviation
          variables, and the professor's τi / τd notation.
        """
    )
    wrong_right_html = mo.Html(
        "<div style='color:#F8FAFC;font-size:1.15em;font-weight:800;margin:18px 0 8px'>"
        "What went wrong — and what went well</div>"
        "<div style='display:flex;gap:12px;flex-wrap:wrap;align-items:stretch'>"
        "<div style='background:#1E293B;border-radius:10px;padding:16px 20px;flex:1 1 340px'>"
        "<div style='color:#F87171;font-weight:800;font-size:1.05em'>What went wrong</div>"
        "<div style='color:#CBD5E1;margin-top:8px;line-height:1.55'>"
        "<p style='margin:0 0 10px'><span style='color:#F8FAFC;font-weight:700'>Dark mode "
        "took four attempts.</span> The exported site renders its widgets in isolated "
        "containers that a stylesheet cannot reach, so three confident &quot;fixes&quot; "
        "changed nothing on screen. The working solution — theme variables, inline styles, "
        "and replacing unreachable widgets — only came after screenshots proved "
        "the code changes were not landing.</p>"
        "<p style='margin:0 0 10px'><span style='color:#F8FAFC;font-weight:700'>Invisible "
        "interface pieces.</span> Dropdowns rendered white-on-white, plots overlapped the "
        "simulator sidebar, and the code excerpts were nearly invisible — all found by "
        "looking at the rendered site, not the code.</p>"
        "<p style='margin:0'><span style='color:#F8FAFC;font-weight:700'>The quiz gave "
        "itself away.</span> The correct answer was always the first "
        "option; the options now shuffle on every load.</p>"
        "</div></div>"
        "<div style='background:#1E293B;border-radius:10px;padding:16px 20px;flex:1 1 340px'>"
        "<div style='color:#22C55E;font-weight:800;font-size:1.05em'>What went well</div>"
        "<div style='color:#CBD5E1;margin-top:8px;line-height:1.55'>"
        "<p style='margin:0 0 10px'><span style='color:#F8FAFC;font-weight:700'>The "
        "plan-first habit.</span> Because the numbers and structure were agreed before "
        "building, the simulator's key results (steady state 3.0 percent, proportional-only "
        "offset of −0.30 points, time constant 7.5 minutes) matched hand calculations at "
        "every check.</p>"
        "<p style='margin:0 0 10px'><span style='color:#F8FAFC;font-weight:700'>"
        "&quot;Verify the rendered page&quot; became a rule.</span> After the dark-mode "
        "saga, no change was reported done until it had been seen working on the live "
        "site.</p>"
        "<p style='margin:0'><span style='color:#F8FAFC;font-weight:700'>AI checking AI — "
        "with a human deciding.</span> Gemini's critique rounds caught real edge cases "
        "(including presets inheriting stray settings) that nobody on the team had "
        "spotted, and every suggestion still passed through human judgement before it "
        "was built.</p>"
        "</div></div>"
        "</div>"
    )
    theory_html = mo.Html(
        "<div style='background:#1E293B;border-left:5px solid #F59E0B;border-radius:10px;"
        "padding:16px 20px;margin-top:16px'>"
        "<div style='color:#F59E0B;font-weight:800;font-size:1.1em'>Dedicated to the "
        "theory taught in class</div>"
        "<div style='color:#CBD5E1;margin-top:8px;line-height:1.6'>"
        "<p style='margin:0 0 10px'>This site was never a generic explainer with a course "
        "theme pasted on. From the model equations onward, it was anchored to Sadie's "
        "Process Dynamics and Control course — and when the fit was not exact, the site "
        "was changed, not the theory. The chest model is linearized the way the lectures "
        "teach it: a first-order Taylor expansion around the operating point, rewritten "
        "in deviation variables. The final critique round worked directly from Sadie's "
        "own lecture notes and homework, and the site was revised to match them.</p>"
        "<p style='margin:0 0 6px'>&#8226; Transfer functions in the homework form: "
        "Gp(s) = Kp / (&#964;s + 1) with &#964; &#8776; 7.5 min and Kp &#8776; "
        "&#8722;0.01125, measurement as pure dead time Gm(s) = e^(−θs) — together the "
        "first-order-plus-time-delay (FOPTD) model named in the lectures.</p>"
        "<p style='margin:0 0 6px'>&#8226; The Final Value Theorem explains why "
        "proportional-only control leaves offset and integral action removes it — and "
        "the simulator shows exactly that: &#8722;0.30 percentage points versus zero.</p>"
        "<p style='margin:0 0 6px'>&#8226; Dead time is treated as what the course says "
        "it is: pure phase lag, &#966; = &#8722;&#952;&#969;, with no change in "
        "amplitude.</p>"
        "<p style='margin:0'>&#8226; Even the notation matches the course — &#964;i and "
        "&#964;d for the integral and derivative times — and every constant on the "
        "teaching pages is derived from the model, not invented for the page.</p>"
        "</div></div>"
    )

    def _flow_box(x, y, title, cap1, cap2, stroke, sw=2):
        cx = x + 136
        cap2_svg = (
            f"<text x='{cx}' y='{y + 76}' text-anchor='middle' font-size='13' "
            f"fill='#CBD5E1'>{cap2}</text>" if cap2 else ""
        )
        return (
            f"<rect x='{x}' y='{y}' width='272' height='92' rx='10' fill='#1E293B' "
            f"stroke='{stroke}' stroke-width='{sw}'/>"
            f"<text x='{cx}' y='{y + 34}' text-anchor='middle' font-size='16' "
            f"font-weight='700' fill='#F8FAFC'>{title}</text>"
            f"<text x='{cx}' y='{y + 58}' text-anchor='middle' font-size='13' "
            f"fill='#CBD5E1'>{cap1}</text>" + cap2_svg
        )

    _flow_svg = (
        "<svg viewBox='0 0 1240 300' xmlns='http://www.w3.org/2000/svg' "
        "style='width:100%;height:auto;display:block' font-family='sans-serif'>"
        "<defs><marker id='fh' markerWidth='9' markerHeight='9' refX='7' refY='3' "
        "orient='auto'><path d='M0,0 L8,3 L0,6 Z' fill='#5EEAD4'/></marker></defs>"
        # row 1, left to right
        + _flow_box(0, 8, "1 · First draft", "Three sections,", "basic layout", "#22C55E")
        + _flow_box(322, 8, "2 · Redesign", "Hero, clickable diagram,", "five sections", "#22D3EE")
        + _flow_box(645, 8, "3 · Dark mode", "Four attempts, then", "the inline-style fix", "#22C55E")
        + _flow_box(967, 8, "4 · Gemini rounds", "Design, edge cases,", "then course theory", "#22D3EE")
        + "<line x1='278' y1='54' x2='314' y2='54' stroke='#5EEAD4' stroke-width='2.5' marker-end='url(#fh)'/>"
        + "<line x1='600' y1='54' x2='637' y2='54' stroke='#5EEAD4' stroke-width='2.5' marker-end='url(#fh)'/>"
        + "<line x1='923' y1='54' x2='959' y2='54' stroke='#5EEAD4' stroke-width='2.5' marker-end='url(#fh)'/>"
        # down to row 2
        + "<line x1='1103' y1='106' x2='1103' y2='188' stroke='#5EEAD4' stroke-width='2.5' marker-end='url(#fh)'/>"
        # row 2, right to left
        + _flow_box(967, 196, "5 · Quiz polish", "Question cards,", "shuffled answers", "#22C55E")
        + _flow_box(645, 196, "6 · Class connection", "Block diagram, linearization,", "course &#964; notation", "#22D3EE")
        + _flow_box(322, 196, "7 · This page", "Written for grading", "", "#F59E0B", 3)
        + "<line x1='961' y1='242' x2='925' y2='242' stroke='#5EEAD4' stroke-width='2.5' marker-end='url(#fh)'/>"
        + "<line x1='639' y1='242' x2='602' y2='242' stroke='#5EEAD4' stroke-width='2.5' marker-end='url(#fh)'/>"
        + "</svg>"
    )
    flow_html = mo.Html(
        "<div style='color:#F8FAFC;font-size:1.15em;font-weight:800;margin:18px 0 8px'>"
        "The road here</div>" + _flow_svg
        + "<div style='color:#94A3B8;margin-top:10px'>More than twenty published "
        "revisions, each verified on the live site. The full revision history is public "
        "in the project's GitHub repository (github.com/sadiebarker05-web/"
        "Pulp-Consistency-Control-).</div>"
    )
    tab_built = mo.vstack(
        [built_hero, video_html, transcript_html, tools_md, split_html, decisions_md,
         theory_html, wrong_right_html, flow_html]
    )

    return (tab_built, tab_dyn, tab_process, tab_sim, tab2, tab3)


@app.cell(hide_code=True)
def _(mo):
    # Custom dark navigation replaces mo.ui.tabs: the tabs widget renders
    # in an isolated container whose light bar cannot be restyled from a
    # notebook. A single radio element is used for the navigation because
    # it is created once (never goes stale) and its labels follow the
    # page's light-on-dark text colours; button-based nav went stale and
    # Marimo's neutral buttons render light regardless of theme variables.
    nav_select = mo.ui.radio(
        options=[
            "Learn the Process",
            "Dynamics & Control",
            "Simulate",
            "Practice: What Can Go Wrong",
            "Code \u2194 Concepts",
            "How This Was Built",
        ],
        value="Learn the Process",
        inline=True,
        label="Go to:",
    )
    return (nav_select,)


@app.cell(hide_code=True)
def _(mo, nav_select, tab_built, tab_dyn, tab_process, tab_sim, tab2, tab3):
    _contents = {
        "Learn the Process": tab_process,
        "Dynamics & Control": tab_dyn,
        "Simulate": tab_sim,
        "Practice: What Can Go Wrong": tab2,
        "Code \u2194 Concepts": tab3,
        "How This Was Built": tab_built,
    }
    mo.vstack(
        [
            nav_select,
            mo.Html(
                "<div style='height:3px;background:linear-gradient(90deg,#22C55E,#2DD4BF);"
                "border-radius:2px;margin:4px 0 14px'></div>"
            ),
            _contents[nav_select.value],
        ]
    )
    return


if __name__ == "__main__":
    app.run()
