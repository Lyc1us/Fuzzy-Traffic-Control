# Fuzzy Logic-Based Intelligent Traffic Light Control

**Author:** Gu Dongyang (Student ID: `1155271042`)  
**Course:** Applied Computational Intelligence  
**Demo Video (YouTube):** https://youtu.be/WNyYMEiusIA

An opposing-backlog-aware **3-input, 27-rule Mamdani fuzzy logic controller** for adaptive two-phase intersection signal timing, paired with a discrete-time Python simulator, a 30-seed paired benchmark, and an interactive Streamlit control room.

![System Architecture](figures/fig1_architecture.png)

## Key Results (30 Paired Seeds × 3 Regimes = 180 Runs)

| Scenario | Fixed Timer (30 s) | Fuzzy Control (27 rules) | Mean Wait Reduction | Peak Queue Reduction | Worst-Case Wait Reduction |
|---|---:|---:|---:|---:|---:|
| **Balanced** (0.18 / 0.18) | 19.52 ± 1.95 s | **16.16 ± 1.93 s** | **-17.2%** | **-12.1%** | **-21.6%** |
| **NS-heavy** (0.32 / 0.08) | 114.90 ± 19.93 s | **30.82 ± 6.23 s** | **-73.2%** | **-68.3%** | **-78.0%** |
| **Surge** (NS 0.45 @ 200–359 s) | 52.43 ± 9.76 s | **29.19 ± 5.55 s** | **-44.3%** | **-27.9%** | **-50.6%** |

- **Online inference latency:** ~0.06 ms (`61 µs`) per phase decision on CPU (zero training data, 100% transparent IF–THEN rules).

![Benchmark Results](figures/fig4_benchmark_results.png)

## Repository Structure

```text
├── app.py                  # Interactive Streamlit control room (replay, comparison, rule explorer)
├── traffic.py              # Discrete-time intersection simulator & 3-input Mamdani fuzzy controller
├── junction.py             # Phase-start SVG intersection visualizer
├── generate_figures.py     # Reproducible 260-DPI figure generator
├── results.csv             # Full 30-seed paired benchmark dataset (180 runs)
├── requirements.txt        # Python dependencies
├── Traffic_Control.pptx    # Final 10-slide project report with demo & repository links
└── figures/                # Architecture, membership/control surfaces, demo & benchmark charts
```

## Quick Start

Requires Python 3.10+.

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Reproducing Benchmarks & Figures

```bash
python traffic.py            # Regenerates results.csv (180 paired runs)
python generate_figures.py   # Regenerates all 5 high-DPI charts in figures/
```
