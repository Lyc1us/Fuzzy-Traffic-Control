import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from junction import intersection
from traffic import GREEN_LEVELS, SCENARIOS, arrivals, decision, output_memberships, simulate

st.set_page_config(page_title="Fuzzy Traffic Signal Lab", page_icon="🚦", layout="wide")
english = st.sidebar.radio("Language / 界面语言", ["English", "中文"], horizontal=True) == "English"


def tr(en, zh):
    return en if english else zh


WORDS_ZH = {
    "few": "少",
    "medium": "中",
    "many": "多",
    "very short": "极短",
    "short": "短",
    "long": "长",
    "very long": "极长",
}


def fmt_word(w):
    return w.title() if english else WORDS_ZH[w]


@st.cache_data(max_entries=24, show_spinner=False)
def run_pair(scenario, seed):
    demand = arrivals(scenario, seed)
    fixed_m, _, fixed_tr = simulate(demand, False)
    fuzzy_m, events, fuzzy_tr = simulate(demand, True)
    fixed_df = pd.DataFrame(fixed_tr).set_index("time")
    fixed_df["total"] = fixed_df["NS"] + fixed_df["EW"]
    fuzzy_df = pd.DataFrame(fuzzy_tr).set_index("time")
    fuzzy_df["total"] = fuzzy_df["NS"] + fuzzy_df["EW"]
    return fixed_m, fuzzy_m, events, fixed_df, fuzzy_df


def render_rule_table(count, wait, opp_count):
    green, rules = decision(count, wait, opp_count)
    rules = sorted(rules, key=lambda r: r[4], reverse=True)
    rows = [
        [fmt_word(r[0]), fmt_word(r[1]), fmt_word(r[2]), fmt_word(r[3]), round(r[4], 3)]
        for r in rules
    ]
    cols = [
        tr("Queue", "当前排队"),
        tr("Wait", "最长等待"),
        tr("Opposing", "对向残留"),
        tr("Green", "绿灯等级"),
        tr("Strength", "触发强度"),
    ]
    st.dataframe(pd.DataFrame(rows, columns=cols), hide_index=True)
    return green, rules


def plot_defuzz(count, wait, opp_count):
    fig, ax = plt.subplots(figsize=(6.2, 2.5), dpi=140)
    green, rules = decision(count, wait, opp_count)
    heights = [0.0] * 5
    for _, _, _, out_lbl, strength in rules:
        idx = GREEN_LEVELS.index(out_lbl)
        heights[idx] = max(heights[idx], strength)
    xs = np.arange(8, 53)
    mus = np.array([output_memberships(s) for s in xs])
    for idx, lbl in enumerate(["VS", "S", "M", "L", "VL"]):
        ax.plot(xs, mus[:, idx], linestyle="--", linewidth=1.1, alpha=0.55, label=lbl)
    agg = np.max(np.minimum(mus, np.array(heights)[None, :]), axis=1)
    ax.fill_between(xs, 0, agg, color="#087D70", alpha=0.35, label="Aggregated")
    ax.plot(xs, agg, color="#087D70", linewidth=2.0)
    ax.axvline(green, color="#D9534F", linewidth=2.2, linestyle="-", label=f"Centroid = {green} s")
    ax.set_xlabel(tr("Green duration (s)", "绿灯时长（秒）"), fontsize=9)
    ax.set_ylabel(tr("Membership μ", "隶属度 μ"), fontsize=9)
    ax.set_ylim(-0.04, 1.15)
    ax.grid(alpha=0.25)
    ax.legend(ncol=4, fontsize=7.5, loc="upper right", frameon=True)
    fig.tight_layout()
    return fig


st.sidebar.header(tr("Simulation settings", "仿真设置"))
scenario_names = dict(
    zip(SCENARIOS, [tr("Balanced", "均衡车流"), tr("NS-heavy", "南北持续繁忙"), tr("Surge", "南北突发车流")])
)
scenario = st.sidebar.selectbox(
    tr("Traffic demand", "车流场景"), SCENARIOS, index=2, format_func=scenario_names.get
)
seed = int(
    st.sidebar.number_input(
        tr("Arrival seed", "车流随机种子"),
        1,
        999,
        1,
        help=tr(
            "Identical arrivals are replayed under both Fixed and Fuzzy controllers.",
            "相同场景和种子下，固定配时与模糊控制面对完全一致的到达序列。",
        ),
    )
)

fixed_m, fuzzy_m, events, fixed_df, history = run_pair(scenario, seed)
if scenario == "Surge" and seed == 1:
    focus = 12  # Phase 12 (t=292s EW restrained to 22s) -> Next hits Phase 13 (t=317s NS extended to 43s)
else:
    focus = next((i for i, e in enumerate(events, 1) if scenario == "Surge" and e["time"] >= 200 and e["axis"] == "NS"), 1)

if st.session_state.get("run_id") != (scenario, seed):
    st.session_state.update(run_id=(scenario, seed), phase=min(focus, len(events)))


def select_phase(value):
    st.session_state.phase = value


st.title(tr("Fuzzy Logic Traffic Signal Control Room", "模糊逻辑智能交通信号控制台"))
st.caption(
    tr(
        "Single intersection  /  Alternating two-phase signal  /  3-Input Mamdani Fuzzy Control (27 rules)",
        "单路口仿真  /  南北与东西交替放行  /  3 输入 Mamdani 模糊控制（27 条规则）",
    )
)

replay, results, lab = st.tabs(
    [tr("Intersection replay", "路口回放"), tr("Performance comparison", "策略对比"), tr("Rule explorer", "规则实验室")]
)
axes = {"NS": tr("North–south", "南北"), "EW": tr("East–west", "东西")}

with replay:
    index = st.slider(tr("Select a phase decision", "选择一次换灯决策"), 1, len(events), key="phase")
    prev, nxt, clock = st.columns([1, 1, 3.2])
    prev.button(tr("← Previous", "← 上一次"), on_click=select_phase, args=(index - 1,), disabled=index == 1)
    nxt.button(tr("Next →", "下一次 →"), on_click=select_phase, args=(index + 1,), disabled=index == len(events))
    e = events[index - 1]
    t, axis = e["time"], e["axis"]
    clock.write(
        tr(
            f"Simulation time **{t} s**  ·  Phase **{index} / {len(events)}**",
            f"仿真时间 **{t} 秒**  ·  第 **{index} / {len(events)}** 次决策",
        )
    )
    road, panel = st.columns([1.4, 1.05])
    with road:
        labels = {a: (name, tr("GO", "放行") if a == axis else tr("STOP", "等待")) for a, name in axes.items()}
        st.image(intersection(history.loc[t], axis, labels), width="stretch")
        st.caption(
            tr(
                "Numbers show total queues at phase start. Each icon represents one vehicle (up to 10 drawn per axis).",
                "数字为换灯时刻各方向排队总数；每个车形代表一辆车（每组最多绘制 10 辆）。",
            )
        )
    with panel:
        st.subheader(tr(f"{axes[axis]} green", f"{axes[axis]}方向放行"))
        st.metric(
            tr("Assigned green", "本次绿灯时长"),
            f"{e['green']} s",
            f"{e['green'] - 30:+d} s " + tr("vs fixed (30 s)", "相对固定配时"),
            delta_color="off",
        )
        opp_axis = "EW" if axis == "NS" else "NS"
        st.write(
            tr(
                f"At switch: **{e['queue']} vehicles** queued on {axes[axis]}, oldest wait **{e['wait']} s**, "
                f"and **{e['opp_queue']} vehicles** residual backlog on {axes[opp_axis]}.",
                f"换灯时，{axes[axis]}方向排队 **{e['queue']} 辆**、最长等待 **{e['wait']} 秒**，"
                f"对向（{axes[opp_axis]}）残留排队 **{e['opp_queue']} 辆**。",
            )
        )
        with st.expander(tr("Inspect active fuzzy rules", "查看触发的模糊规则"), expanded=True):
            render_rule_table(e["queue"], e["wait"], e["opp_queue"])

    c_left, c_right = st.columns(2)
    with c_left:
        st.subheader(tr("Directional queues (Fuzzy)", "分方向队列变化（模糊控制）"))
        if t > 0:
            st.line_chart(
                history.loc[:t, ["NS", "EW"]].rename(columns=axes),
                color=["#123447", "#087D70"],
                x_label=tr("Simulation time (s)", "仿真时间（秒）"),
                y_label=tr("Vehicles", "排队车辆（辆）"),
                height=230,
            )
        else:
            st.caption(tr("Select Next → to watch queues evolve.", "点击「下一次 →」观察队列演化。"))
    with c_right:
        st.subheader(tr("Total queue: Fixed vs Fuzzy", "总排队对比（固定配时 vs 模糊控制）"))
        if t > 0:
            comp = pd.DataFrame(
                {
                    tr("Fixed (30 s)", "固定配时"): fixed_df["total"],
                    tr("Fuzzy Control", "模糊控制"): history["total"],
                }
            ).fillna(0).loc[:t]
            st.line_chart(
                comp,
                color=["#C44E52", "#087D70"],
                x_label=tr("Simulation time (s)", "仿真时间（秒）"),
                y_label=tr("Total queued vehicles", "总排队车辆（辆）"),
                height=230,
            )
        else:
            st.caption(tr("Select Next → to compare total queues.", "点击「下一次 →」对比总排队长度。"))

with results:
    st.subheader(tr("Fixed timer vs Fuzzy control on identical arrivals", "同一批车辆，两种配时策略对比"))
    st.caption(
        tr(
            f"Full run ({scenario}, seed {seed}): {fuzzy_m['vehicles']} vehicles tracked until all queues clear.",
            f"当前场景完整仿真（{scenario_names[scenario]}，种子 {seed}），共 {fuzzy_m['vehicles']} 辆车，统计至队列全部清空。",
        )
    )
    c1, c2 = st.columns(2)
    c1.metric(tr("Fixed timer · Mean wait", "固定配时 · 平均等待"), f"{fixed_m['avg']:.1f} s", border=True)
    c2.metric(
        tr("Fuzzy control · Mean wait", "模糊控制 · 平均等待"),
        f"{fuzzy_m['avg']:.1f} s",
        f"{fuzzy_m['avg'] - fixed_m['avg']:+.1f} s ({(fuzzy_m['avg'] - fixed_m['avg']) / fixed_m['avg'] * 100:+.1f}%)",
        delta_color="inverse",
        border=True,
    )
    frame = pd.DataFrame(
        [fixed_m, fuzzy_m],
        index=[tr("Fixed Timer (30 s)", "固定配时 (30 s)"), tr("Fuzzy Control (27 rules)", "模糊控制 (27 规则)")],
    )
    st.dataframe(
        frame[["avg", "NS", "EW", "peak", "max_wait"]]
        .rename(
            columns={
                "avg": tr("Mean wait (s)", "平均等待 (s)"),
                "NS": tr("NS wait (s)", "南北等待 (s)"),
                "EW": tr("EW wait (s)", "东西等待 (s)"),
                "peak": tr("Peak queue", "峰值队列"),
                "max_wait": tr("Worst wait (s)", "最大等待 (s)"),
            }
        )
        .round(1),
    )

with lab:
    st.subheader(tr("Interactive Mamdani inference explorer", "交互式 Mamdani 模糊推理实验室"))
    col_in, col_viz = st.columns([1, 1.35])
    with col_in:
        count = st.slider(tr("Current queued vehicles", "当前方向排队车辆（辆）"), 0, 30, 18)
        if count == 0:
            wait = 0
            st.info(tr("Queue is empty -> oldest wait is locked to 0 s.", "排队为空时，最长等待时间固定为 0 秒。"))
        else:
            wait = st.slider(tr("Current oldest wait (s)", "当前最长等待时间（秒）"), 0, 90, 51)
        opp_count = st.slider(tr("Opposing residual queue", "对向残留排队（辆）"), 0, 20, 2)
        green, _ = render_rule_table(count, wait, opp_count)
        st.metric(tr("Defuzzified green duration", "解模糊输出绿灯时长"), f"{green} s")
    with col_viz:
        fig = plot_defuzz(count, wait, opp_count)
        st.pyplot(fig)
        plt.close(fig)
