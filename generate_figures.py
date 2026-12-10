"""Generate publication-quality figures styled for crisp white floating PPT cards."""
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd

import traffic

OUT = Path("figures")
OUT.mkdir(exist_ok=True)

NAVY = "#1B4978"
TEAL = "#0D9488"
TEAL_DARK = "#0F766E"
AMBER = "#D97706"
CORAL = "#E05252"
SLATE = "#475569"
BG = "#FFFFFF"
SOFT_BG = "#F8FAFC"
LIGHT_TEAL = "#CCFBF1"
LIGHT_NAVY = "#E2E8F0"
GRID = "#E2E8F0"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
        "figure.facecolor": BG,
        "axes.facecolor": BG,
        "text.color": NAVY,
        "axes.labelcolor": NAVY,
        "xtick.color": SLATE,
        "ytick.color": SLATE,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)


def make_architecture():
    fig, ax = plt.subplots(figsize=(11.6, 4.15), dpi=260)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 12)
    ax.set_ylim(0.05, 4.65)
    ax.axis("off")

    def draw_box(x, y, w, h, title, subtitle, fc=BG, ec=NAVY, title_color=NAVY, lw=1.6):
        # Soft drop shadow
        sh = patches.FancyBboxPatch(
            (x + 0.04, y - 0.05),
            w,
            h,
            boxstyle="round,pad=0.05,rounding_size=0.16",
            facecolor="#E2E8F0",
            edgecolor="none",
            alpha=0.7,
        )
        ax.add_patch(sh)
        box = patches.FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.05,rounding_size=0.16",
            facecolor=fc,
            edgecolor=ec,
            linewidth=lw,
        )
        ax.add_patch(box)
        ax.text(x + w / 2, y + h * 0.67, title, ha="center", va="center", fontsize=11.3, fontweight="bold", color=title_color)
        ax.text(x + w / 2, y + h * 0.28, subtitle, ha="center", va="center", fontsize=9.0, color=SLATE, linespacing=1.28)

    # Dashed controller container
    core = patches.FancyBboxPatch(
        (2.56, 2.34),
        7.52,
        1.88,
        boxstyle="round,pad=0.04,rounding_size=0.18",
        facecolor="#F0FDFA",
        edgecolor=TEAL,
        linewidth=1.4,
        linestyle="--",
    )
    ax.add_patch(core)
    ax.text(
        6.32,
        4.40,
        "Opposing-Aware Mamdani Fuzzy Controller  •  ~0.06 ms / phase decision",
        ha="center",
        va="center",
        fontsize=10.3,
        fontweight="bold",
        color=TEAL_DARK,
        bbox=dict(boxstyle="round,pad=0.25", fc=LIGHT_TEAL, ec=TEAL, lw=0.8),
    )

    draw_box(0.22, 2.58, 2.04, 1.35, "1. Traffic Plant", "Two FIFO queues\n(NS & EW arrivals)", fc="#EFF6FC", ec=NAVY)
    draw_box(2.74, 2.58, 2.15, 1.35, "2. Fuzzification", "Queue (0 / 8 / 16)\nWait (0 / 30 / 60 s)\nOpposing (0 / 4 / 8)", fc=BG, ec=TEAL, title_color=TEAL_DARK)
    draw_box(5.35, 2.58, 2.25, 1.35, "3. Mamdani Rules", "27 IF–THEN rules\n3 inputs × 3 sets\nMin-AND / Max-Agg", fc=LIGHT_TEAL, ec=TEAL_DARK, title_color=NAVY, lw=2.0)
    draw_box(8.05, 2.58, 1.85, 1.35, "4. Defuzzify", "Discrete centroid\n5 output sets\nGreen: 12–48 s", fc=BG, ec=TEAL, title_color=TEAL_DARK)
    draw_box(10.32, 2.58, 1.48, 1.35, "5. Signal", "Hold green\n+ 3s all-red\nSwitch axis", fc="#EFF6FC", ec=NAVY)

    arrow_kw = dict(arrowstyle="-|>,head_length=0.62,head_width=0.35", color=NAVY, lw=1.9)
    for x1, x2 in [(2.32, 2.68), (4.95, 5.29), (7.66, 7.99), (9.96, 10.26)]:
        ax.annotate("", xy=(x2, 3.25), xytext=(x1, 3.25), arrowprops=arrow_kw)

    draw_box(
        2.35,
        0.32,
        7.50,
        1.20,
        "Closed-Loop Feedback at Every Phase Switch",
        "Serve ≤ 1 vehicle / 2 s during green   •   Opposing axis stays red\nUpdated queue length, oldest wait, and opposing residual backlog feed the next decision",
        fc="#FFFBEB",
        ec=AMBER,
        title_color="#B45309",
        lw=1.5,
    )

    ax.plot([11.06, 11.06, 9.93], [2.52, 0.92, 0.92], color=AMBER, lw=2.1)
    ax.annotate("", xy=(9.90, 0.92), xytext=(10.10, 0.92), arrowprops=dict(arrowstyle="-|>,head_length=0.62,head_width=0.35", color=AMBER, lw=2.1))
    ax.plot([2.29, 1.24, 1.24], [0.92, 0.92, 2.50], color=AMBER, lw=2.1)
    ax.annotate("", xy=(1.24, 2.53), xytext=(1.24, 2.34), arrowprops=dict(arrowstyle="-|>,head_length=0.62,head_width=0.35", color=AMBER, lw=2.1))

    fig.tight_layout(pad=0.15)
    fig.savefig(OUT / "fig1_architecture.png", dpi=260, facecolor=BG)
    plt.close(fig)


def make_memberships_and_surfaces():
    fig = plt.figure(figsize=(11.6, 5.05), dpi=260, facecolor=BG)
    gs = fig.add_gridspec(2, 6, height_ratios=[0.95, 1.28], hspace=0.50, wspace=0.55)

    ax1 = fig.add_subplot(gs[0, 0:2])
    xq = np.linspace(0, 20, 200)
    yq = np.array([traffic.memberships(v, 8) for v in xq])
    for idx, (lbl, col) in enumerate([("Few", TEAL), ("Medium", AMBER), ("Many", CORAL)]):
        ax1.plot(xq, yq[:, idx], lw=2.2, color=col, label=lbl)
        ax1.fill_between(xq, 0, yq[:, idx], color=col, alpha=0.07)
    ax1.set_title("Current Queue MF (0 / 8 / 16 veh)", fontsize=10, fontweight="bold", pad=6)
    ax1.set_xlabel("Vehicles", fontsize=8.5)
    ax1.set_ylabel("Membership μ", fontsize=8.8)
    ax1.set_ylim(-0.04, 1.12)
    ax1.grid(color=GRID, lw=0.7)
    ax1.legend(fontsize=7.6, loc="center right", frameon=True, facecolor=BG, edgecolor=GRID)

    ax2 = fig.add_subplot(gs[0, 2:4])
    xw = np.linspace(0, 75, 200)
    yw = np.array([traffic.memberships(v, 30) for v in xw])
    for idx, (lbl, col) in enumerate([("Short", TEAL), ("Medium", AMBER), ("Long", CORAL)]):
        ax2.plot(xw, yw[:, idx], lw=2.2, color=col, label=lbl)
        ax2.fill_between(xw, 0, yw[:, idx], color=col, alpha=0.07)
    ax2.set_title("Oldest Wait MF (0 / 30 / 60 s)", fontsize=10, fontweight="bold", pad=6)
    ax2.set_xlabel("Seconds (Opposing MF: 0 / 4 / 8 veh)", fontsize=8.5)
    ax2.set_ylim(-0.04, 1.12)
    ax2.grid(color=GRID, lw=0.7)
    ax2.legend(fontsize=7.6, loc="center right", frameon=True, facecolor=BG, edgecolor=GRID)

    ax3 = fig.add_subplot(gs[0, 4:6])
    xg = np.linspace(8, 52, 220)
    yg = np.array([traffic.output_memberships(v) for v in xg])
    colors5 = ["#0D9488", "#10B981", "#F59E0B", "#EA580C", "#DC2626"]
    for idx, (lbl, col) in enumerate(zip(["VS", "S", "M", "L", "VL"], colors5)):
        ax3.plot(xg, yg[:, idx], lw=2.1, color=col, label=lbl)
        ax3.fill_between(xg, 0, yg[:, idx], color=col, alpha=0.06)
    ax3.set_title("Output Green MF (Centroid: 12–48 s)", fontsize=10, fontweight="bold", pad=6)
    ax3.set_xlabel("Green duration (s)", fontsize=8.5)
    ax3.set_ylim(-0.04, 1.30)
    ax3.grid(color=GRID, lw=0.7)
    ax3.legend(fontsize=7.3, ncol=5, loc="upper center", frameon=True, facecolor=BG, edgecolor=GRID, columnspacing=0.6, handlelength=1.1)

    qs = np.arange(0, 21)
    ws = np.arange(0, 71, 2)
    last_im = None
    for panel_idx, (opp, col_slice, title) in enumerate(
        [
            (0, slice(0, 3), "Control Surface (Opposing Backlog = 0 veh)"),
            (6, slice(3, 6), "Control Surface (Opposing Backlog = 6 veh)"),
        ]
    ):
        ax = fig.add_subplot(gs[1, col_slice])
        ax.spines["top"].set_visible(True)
        ax.spines["right"].set_visible(True)
        Z = np.zeros((len(qs), len(ws)))
        for i, q in enumerate(qs):
            for j, w in enumerate(ws):
                Z[i, j] = traffic.decision(int(q), int(w), opp)[0]
        last_im = ax.imshow(
            Z,
            origin="lower",
            aspect="auto",
            extent=[ws[0], ws[-1], qs[0], qs[-1]],
            cmap="YlGnBu",
            vmin=12,
            vmax=48,
        )
        cs = ax.contour(ws, qs, Z, levels=[16, 22, 28, 34, 40, 46], colors="white", linewidths=1.0, alpha=0.9)
        ax.clabel(cs, fmt="%d s", fontsize=8.2, colors="white")
        ax.set_title(title, fontsize=10.2, fontweight="bold", pad=6)
        ax.set_xlabel("Oldest Wait (s)", fontsize=9)
        if panel_idx == 0:
            ax.set_ylabel("Current Queue (veh)", fontsize=9)

    fig.subplots_adjust(left=0.06, right=0.90, top=0.93, bottom=0.10)
    cax = fig.add_axes([0.92, 0.10, 0.016, 0.38])
    cbar = fig.colorbar(last_im, cax=cax)
    cbar.set_label("Green (s)", fontsize=9)
    fig.savefig(OUT / "fig2_memberships_surface.png", dpi=260, facecolor=BG)
    plt.close(fig)


def make_demo_snapshot():
    demand = traffic.arrivals("Surge", 1)
    _, _, tr_fix = traffic.simulate(demand, False)
    _, ev_fuz, tr_fuz = traffic.simulate(demand, True)
    df_fix = pd.DataFrame(tr_fix).set_index("time")
    df_fuz = pd.DataFrame(tr_fuz).set_index("time")

    fig = plt.figure(figsize=(11.6, 4.15), dpi=260, facecolor=BG)
    gs = fig.add_gridspec(1, 2, width_ratios=[1.48, 1.0], wspace=0.24)

    ax = fig.add_subplot(gs[0, 0])
    ax.axvspan(200, 359, color="#FEE2E2", alpha=0.55, label="NS Surge window (200–359 s)")
    ax.plot(df_fix.index, df_fix["NS"] + df_fix["EW"], color=CORAL, lw=2.0, ls="--", alpha=0.9, label="Fixed (30 s): avg 36.5 s, peak 29")
    ax.plot(df_fuz.index, df_fuz["NS"] + df_fuz["EW"], color=TEAL, lw=2.5, label="Fuzzy Control: avg 25.5 s, peak 19")
    ax.fill_between(df_fuz.index, 0, df_fuz["NS"] + df_fuz["EW"], color=TEAL, alpha=0.08)

    p12 = ev_fuz[11]
    p13 = ev_fuz[12]
    ax.axvline(p12["time"], color=NAVY, lw=1.1, ls=":")
    ax.axvline(p13["time"], color=TEAL_DARK, lw=1.3, ls=":")
    ax.annotate(
        f"Phase 12 ({p12['time']}s)\nEW=4, opp NS=6\n→ 22s green (-8s)",
        xy=(p12["time"], p12["queue"] + p12["opp_queue"]),
        xytext=(42, 20.5),
        fontsize=8.3,
        fontweight="bold",
        color=NAVY,
        bbox=dict(boxstyle="round,pad=0.32", fc=SOFT_BG, ec=NAVY, lw=1.0),
        arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.2),
    )
    ax.annotate(
        f"Phase 13 ({p13['time']}s)\nNS=18, wait=51s, opp=2\n→ 43s green (+13s)",
        xy=(p13["time"], p13["queue"] + p13["opp_queue"]),
        xytext=(385, 22),
        fontsize=8.3,
        fontweight="bold",
        color=TEAL_DARK,
        bbox=dict(boxstyle="round,pad=0.32", fc=LIGHT_TEAL, ec=TEAL, lw=1.1),
        arrowprops=dict(arrowstyle="-|>", color=TEAL_DARK, lw=1.2),
    )
    ax.set_title("Surge Scenario (Seed 1): Total Queued Vehicles Over Time", fontsize=10.5, fontweight="bold", pad=8)
    ax.set_xlabel("Simulation Time (s)", fontsize=9.2)
    ax.set_ylabel("Total Queued Vehicles (NS + EW)", fontsize=9.2)
    ax.set_xlim(0, 620)
    ax.set_ylim(0, 35)
    ax.grid(color=GRID, lw=0.7)
    ax.legend(fontsize=8.0, loc="upper left", frameon=True, facecolor=BG, edgecolor=GRID)

    ax2 = fig.add_subplot(gs[0, 1])
    green, rules = traffic.decision(p13["queue"], p13["wait"], p13["opp_queue"])
    heights = [0.0] * 5
    for _, _, _, out_lbl, strength in rules:
        heights[traffic.GREEN_LEVELS.index(out_lbl)] = max(heights[traffic.GREEN_LEVELS.index(out_lbl)], strength)
    xs = np.arange(8, 53)
    mus = np.array([traffic.output_memberships(s) for s in xs])
    colors5 = ["#0D9488", "#10B981", "#F59E0B", "#EA580C", "#DC2626"]
    for idx, (lbl, col) in enumerate(zip(["VS", "S", "M", "L", "VL"], colors5)):
        ax2.plot(xs, mus[:, idx], ls="--", lw=1.1, alpha=0.5, color=col, label=lbl)
    agg = np.max(np.minimum(mus, np.array(heights)[None, :]), axis=1)
    ax2.fill_between(xs, 0, agg, color=TEAL, alpha=0.30, label="Clipped Agg.")
    ax2.plot(xs, agg, color=TEAL_DARK, lw=2.3)
    ax2.axvline(green, color=CORAL, lw=2.4, label=f"Centroid = {green} s")
    ax2.set_title("Phase 13 Defuzzification (q=18, w=51s, opp=2)", fontsize=10.2, fontweight="bold", pad=8)
    ax2.set_xlabel("Green Duration (s)", fontsize=9.2)
    ax2.set_ylabel("Membership Degree μ", fontsize=9.2)
    ax2.set_ylim(-0.04, 1.18)
    ax2.grid(color=GRID, lw=0.7)
    ax2.legend(fontsize=7.6, ncol=2, loc="upper left", frameon=True, facecolor=BG, edgecolor=GRID)

    fig.subplots_adjust(left=0.06, right=0.98, top=0.90, bottom=0.14)
    fig.savefig(OUT / "fig3_demo_snapshot.png", dpi=260, facecolor=BG)
    plt.close(fig)


def make_benchmark_results():
    df = pd.read_csv("results.csv")
    g = df.groupby(["scenario", "strategy"])[["avg", "NS", "EW", "peak", "max_wait"]].agg(["mean", "std"])
    scenarios = list(traffic.SCENARIOS)
    strategies = ["Fixed", "Fuzzy"]
    labels = ["Fixed Timer (30 s)", "Fuzzy Control (27 rules)"]
    colors = ["#E05A5A", TEAL]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 4.15), dpi=260, facecolor=BG)
    x = np.arange(len(scenarios))
    w = 0.34

    for i, (st, lbl, col) in enumerate(zip(strategies, labels, colors)):
        means = [g.loc[(sc, st), ("avg", "mean")] for sc in scenarios]
        stds = [g.loc[(sc, st), ("avg", "std")] for sc in scenarios]
        offset = (i - 0.5) * w
        bars = ax1.bar(x + offset, means, w, yerr=stds, capsize=4, color=col, edgecolor="none", label=lbl, error_kw=dict(ecolor=NAVY, lw=1.15))
        for b, m, sd in zip(bars, means, stds):
            ax1.text(b.get_x() + b.get_width() / 2, m + sd + 2.4, f"{m:.1f}s", ha="center", va="bottom", fontsize=9.3, fontweight="bold", color=NAVY)

    for idx, sc in enumerate(scenarios):
        f_m = g.loc[(sc, "Fixed"), ("avg", "mean")]
        z_m = g.loc[(sc, "Fuzzy"), ("avg", "mean")]
        z_sd = g.loc[(sc, "Fuzzy"), ("avg", "std")]
        red = (f_m - z_m) / f_m * 100
        ax1.annotate(
            f"-{red:.1f}%",
            xy=(idx + 0.5 * w, z_m + z_sd + 14.0),
            ha="center",
            fontsize=8.9,
            fontweight="bold",
            color=TEAL_DARK,
            bbox=dict(boxstyle="round,pad=0.24", fc=LIGHT_TEAL, ec=TEAL, lw=0.9),
        )

    ax1.set_xticks(x)
    ax1.set_xticklabels(scenarios, fontsize=10.5, fontweight="bold", color=NAVY)
    ax1.set_ylabel("Mean Queue Wait (s / vehicle)", fontsize=9.3)
    ax1.set_title("Mean Queue Wait (30 Paired Seeds, Mean ± SD)", fontsize=10.6, fontweight="bold", pad=8)
    ax1.set_ylim(0, 152)
    ax1.grid(axis="y", color=GRID, lw=0.7)
    ax1.set_axisbelow(True)
    ax1.legend(fontsize=8.6, loc="upper right", frameon=True, facecolor=BG, edgecolor=GRID)

    for i, (st, lbl, col) in enumerate(zip(strategies, labels, colors)):
        means = [g.loc[(sc, st), ("peak", "mean")] for sc in scenarios]
        stds = [g.loc[(sc, st), ("peak", "std")] for sc in scenarios]
        offset = (i - 0.5) * w
        bars = ax2.bar(x + offset, means, w, yerr=stds, capsize=4, color=col, edgecolor="none", label=lbl, error_kw=dict(ecolor=NAVY, lw=1.15))
        for b, m, sd in zip(bars, means, stds):
            ax2.text(b.get_x() + b.get_width() / 2, m + sd + 1.3, f"{m:.1f}", ha="center", va="bottom", fontsize=9.3, fontweight="bold", color=NAVY)

    for idx, sc in enumerate(scenarios):
        f_p = g.loc[(sc, "Fixed"), ("peak", "mean")]
        z_p = g.loc[(sc, "Fuzzy"), ("peak", "mean")]
        z_sd = g.loc[(sc, "Fuzzy"), ("peak", "std")]
        red = (f_p - z_p) / f_p * 100
        ax2.annotate(
            f"-{red:.1f}%",
            xy=(idx + 0.5 * w, z_p + z_sd + 7.8),
            ha="center",
            fontsize=8.9,
            fontweight="bold",
            color=TEAL_DARK,
            bbox=dict(boxstyle="round,pad=0.24", fc=LIGHT_TEAL, ec=TEAL, lw=0.9),
        )

    ax2.set_xticks(x)
    ax2.set_xticklabels(scenarios, fontsize=10.5, fontweight="bold", color=NAVY)
    ax2.set_ylabel("Peak Single-Axis Queue (vehicles)", fontsize=9.3)
    ax2.set_title("Peak Queue Containment (30 Paired Seeds, Mean ± SD)", fontsize=10.6, fontweight="bold", pad=8)
    ax2.set_ylim(0, 82)
    ax2.grid(axis="y", color=GRID, lw=0.7)
    ax2.set_axisbelow(True)
    ax2.legend(fontsize=8.6, loc="upper right", frameon=True, facecolor=BG, edgecolor=GRID)

    fig.subplots_adjust(left=0.06, right=0.98, top=0.90, bottom=0.12, wspace=0.22)
    fig.savefig(OUT / "fig4_benchmark_results.png", dpi=260, facecolor=BG)
    plt.close(fig)


def make_fairness_tail():
    df = pd.read_csv("results.csv")
    g = df.groupby(["scenario", "strategy"])[["NS", "EW", "max_wait"]].mean()
    strategies = ["Fixed", "Fuzzy"]
    labels = ["Fixed Timer (30 s)", "Fuzzy Control"]
    colors = ["#E05A5A", TEAL]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 3.80), dpi=260, facecolor=BG)

    cats = ["NS (Busy Axis)", "EW (Quiet Axis)"]
    x = np.arange(len(cats))
    w = 0.34
    for i, (st, lbl, col) in enumerate(zip(strategies, labels, colors)):
        vals = [g.loc[("NS-heavy", st), "NS"], g.loc[("NS-heavy", st), "EW"]]
        bars = ax1.bar(x + (i - 0.5) * w, vals, w, color=col, edgecolor="none", label=lbl)
        for b, v in zip(bars, vals):
            ax1.text(b.get_x() + b.get_width() / 2, v + 2.8, f"{v:.1f}s", ha="center", va="bottom", fontsize=9.4, fontweight="bold", color=NAVY)
    ax1.annotate(
        "-76.1%",
        xy=(0 + 0.5 * w, g.loc[("NS-heavy", "Fuzzy"), "NS"] + 17.5),
        ha="center",
        fontsize=8.9,
        fontweight="bold",
        color=TEAL_DARK,
        bbox=dict(boxstyle="round,pad=0.24", fc=LIGHT_TEAL, ec=TEAL, lw=0.9),
    )
    ax1.set_xticks(x)
    ax1.set_xticklabels(cats, fontsize=10.2, fontweight="bold", color=NAVY)
    ax1.set_ylabel("Mean Wait (s / vehicle)", fontsize=9.3)
    ax1.set_title("NS-heavy Directional Trade-off (30 Seeds)", fontsize=10.6, fontweight="bold", pad=8)
    ax1.set_ylim(0, 162)
    ax1.grid(axis="y", color=GRID, lw=0.7)
    ax1.set_axisbelow(True)
    ax1.legend(fontsize=8.6, loc="upper right", frameon=True, facecolor=BG, edgecolor=GRID)

    scenarios = list(traffic.SCENARIOS)
    x2 = np.arange(len(scenarios))
    for i, (st, lbl, col) in enumerate(zip(strategies, labels, colors)):
        vals = [g.loc[(sc, st), "max_wait"] for sc in scenarios]
        bars = ax2.bar(x2 + (i - 0.5) * w, vals, w, color=col, edgecolor="none", label=lbl)
        for b, v in zip(bars, vals):
            ax2.text(b.get_x() + b.get_width() / 2, v + 5.0, f"{v:.0f}s", ha="center", va="bottom", fontsize=9.3, fontweight="bold", color=NAVY)
    for idx, sc in enumerate(scenarios):
        f_w = g.loc[(sc, "Fixed"), "max_wait"]
        z_w = g.loc[(sc, "Fuzzy"), "max_wait"]
        red = (f_w - z_w) / f_w * 100
        ax2.annotate(
            f"-{red:.1f}%",
            xy=(idx + 0.5 * w, z_w + 27),
            ha="center",
            fontsize=8.8,
            fontweight="bold",
            color=TEAL_DARK,
            bbox=dict(boxstyle="round,pad=0.22", fc=LIGHT_TEAL, ec=TEAL, lw=0.9),
        )
    ax2.set_xticks(x2)
    ax2.set_xticklabels(scenarios, fontsize=10.2, fontweight="bold", color=NAVY)
    ax2.set_ylabel("Worst-Case Vehicle Wait (s)", fontsize=9.3)
    ax2.set_title("Tail Delay / Fairness: Max Wait Drops Up to 78%", fontsize=10.6, fontweight="bold", pad=8)
    ax2.set_ylim(0, 315)
    ax2.grid(axis="y", color=GRID, lw=0.7)
    ax2.set_axisbelow(True)
    ax2.legend(fontsize=8.6, loc="upper right", frameon=True, facecolor=BG, edgecolor=GRID)

    fig.subplots_adjust(left=0.06, right=0.98, top=0.88, bottom=0.14, wspace=0.22)
    fig.savefig(OUT / "fig5_fairness_tail.png", dpi=260, facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    make_architecture()
    make_memberships_and_surfaces()
    make_demo_snapshot()
    make_benchmark_results()
    make_fairness_tail()
    print("Generated 5 card-native white-theme figures in figures/")
