"""Two-phase FIFO intersection comparing a Fixed 30s timer against a 3-input Mamdani Fuzzy controller."""
from collections import deque
from random import Random
from statistics import mean
import csv

SCENARIOS = ("Balanced", "NS-heavy", "Surge")
STRATEGIES = ("Fixed", "Fuzzy")
SEEDS = range(1, 31)

QUEUE_LEVELS = ("few", "medium", "many")
WAIT_LEVELS = ("short", "medium", "long")
GREEN_LEVELS = ("very short", "short", "medium", "long", "very long")

# 3-input (current queue, current wait, opposing residual backlog) -> 5-level green (27 rules)
# Axes: [curr_q][curr_w][opp_q] -> 0=very short, 1=short, 2=medium, 3=long, 4=very long
RULES = (
    # curr_q = few
    (
        (0, 0, 0),  # wait short:  opp few/med/many
        (1, 0, 0),  # wait medium: opp few/med/many
        (2, 1, 0),  # wait long:   opp few/med/many
    ),
    # curr_q = medium
    (
        (1, 1, 0),  # wait short:  opp few/med/many
        (2, 1, 1),  # wait medium: opp few/med/many
        (3, 2, 1),  # wait long:   opp few/med/many
    ),
    # curr_q = many
    (
        (3, 2, 1),  # wait short:  opp few/med/many
        (4, 3, 2),  # wait medium: opp few/med/many
        (4, 3, 2),  # wait long:   opp few/med/many
    ),
)

GREEN_CENTERS = (8, 19, 30, 41, 52)
GREEN_STEP = 11.0


def memberships(value, midpoint):
    """Three linear membership functions: shoulders at 0 and 2m, triangle peaked at m."""
    ratio = min(2.0, max(0.0, value / midpoint))
    return max(0.0, 1.0 - ratio), 1.0 - abs(ratio - 1.0), max(0.0, ratio - 1.0)


def output_memberships(second):
    """Five linear output membership functions centered at 8, 19, 30, 41, 52 s."""
    res = []
    for idx, c in enumerate(GREEN_CENTERS):
        if idx == 0:
            mu = 1.0 if second <= c else max(0.0, 1.0 - (second - c) / GREEN_STEP)
        elif idx == len(GREEN_CENTERS) - 1:
            mu = 1.0 if second >= c else max(0.0, 1.0 - (c - second) / GREEN_STEP)
        else:
            mu = max(0.0, 1.0 - abs(second - c) / GREEN_STEP)
        res.append(mu)
    return tuple(res)


def decision(count, wait, opp_count=0):
    """Opposing-backlog-aware 3-input (27-rule) Mamdani controller -> green in [12, 48] s."""
    active = []
    heights = [0.0] * 5
    for i, a in enumerate(memberships(count, 8)):
        for j, b in enumerate(memberships(wait, 30)):
            for k, c in enumerate(memberships(opp_count, 4)):
                strength = min(a, b, c)
                if strength:
                    level = RULES[i][j][k]
                    heights[level] = max(heights[level], strength)
                    active.append((QUEUE_LEVELS[i], WAIT_LEVELS[j], QUEUE_LEVELS[k], GREEN_LEVELS[level], strength))
    seconds = range(8, 53)
    weights = [max(min(h, mu) for h, mu in zip(heights, output_memberships(s))) for s in seconds]
    green = round(sum(s * w for s, w in zip(seconds, weights)) / sum(weights))
    return green, active


def arrivals(scenario, seed):
    """Generate 600 seconds of paired NS / EW Bernoulli vehicle arrivals."""
    rng = Random(seed)
    demand = []
    for t in range(600):
        ns, ew = {
            "Balanced": (0.18, 0.18),
            "NS-heavy": (0.32, 0.08),
            "Surge": (0.45 if 200 <= t < 360 else 0.12, 0.12),
        }[scenario]
        demand.append((rng.random() < ns, rng.random() < ew))
    return demand


def simulate(demand, fuzzy=True):
    """Replay a fixed arrival trace under Fixed (30 s) or Fuzzy control."""
    if isinstance(fuzzy, str):
        fuzzy = fuzzy == "Fuzzy"
    queues = [deque(), deque()]
    waits = [[], []]
    events, trace = [], []
    start, green, axis, t, peak = 0, 0, 0, 0, 0
    while t < len(demand) or any(queues):
        if t < len(demand):
            for i, arrived in enumerate(demand[t]):
                if arrived:
                    queues[i].append(t)
        if t == start:
            queue = queues[axis]
            opp = queues[1 - axis]
            oldest = t - queue[0] if queue else 0
            green = decision(len(queue), oldest, len(opp))[0] if fuzzy else 30
            events.append(
                dict(
                    time=t,
                    axis=("NS", "EW")[axis],
                    queue=len(queue),
                    wait=oldest,
                    opp_queue=len(opp),
                    green=green,
                )
            )
        elapsed = t - start
        sizes = tuple(map(len, queues))
        peak = max(peak, *sizes)
        trace.append(dict(time=t, NS=sizes[0], EW=sizes[1]))
        if elapsed < green and elapsed % 2 == 0 and queues[axis]:
            waits[axis].append(t - queues[axis].popleft())
        t += 1
        if t == start + green + 3:
            start, axis = t, 1 - axis
    all_waits = waits[0] + waits[1]
    assert len(all_waits) == sum(sum(row) for row in demand)
    max_wait = max(all_waits) if all_waits else 0
    return (
        dict(
            vehicles=len(all_waits),
            avg=mean(all_waits) if all_waits else 0.0,
            NS=mean(waits[0]) if waits[0] else 0.0,
            EW=mean(waits[1]) if waits[1] else 0.0,
            peak=peak,
            max_wait=max_wait,
        ),
        events,
        trace,
    )


if __name__ == "__main__":
    rows = []
    for scenario in SCENARIOS:
        for seed in SEEDS:
            demand = arrivals(scenario, seed)
            for strategy in STRATEGIES:
                metrics, _, _ = simulate(demand, strategy == "Fuzzy")
                rows.append(dict(scenario=scenario, seed=seed, strategy=strategy, **metrics))
    with open("results.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
