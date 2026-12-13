#!/usr/bin/env python3
"""Plot PPK2 exports (ppk/*.csv.gz) and the brightness table.

Usage: python3 scripts/plot.py [outdir]
PPK2 CSV format: Timestamp(ms),Current(uA) at 100 kHz/10 kHz sampling.
"""
import csv
import gzip
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "ppk"


def load(name, bin_ms=10.0):
    """Load a PPK2 export and reduce to mean/min/max per bin."""
    with gzip.open(DATA / name, "rt") as f:
        a = np.loadtxt(f, delimiter=",", skiprows=1)
    t, i = a[:, 0], a[:, 1] / 1000.0  # ms, mA
    idx = (t // bin_ms).astype(int)
    n = idx.max() + 1
    cnt = np.bincount(idx, minlength=n)
    mean = np.bincount(idx, weights=i, minlength=n) / np.maximum(cnt, 1)
    mx = np.full(n, -np.inf)
    mn = np.full(n, np.inf)
    np.maximum.at(mx, idx, i)
    np.minimum.at(mn, idx, i)
    return (np.arange(n) * bin_ms / 1000.0), mean, mn, mx


def trace(name, out, title, log=False, bin_ms=10.0):
    t, mean, mn, mx = load(name, bin_ms)
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.fill_between(t, mn, mx, alpha=0.3, lw=0, label="min-max")
    ax.plot(t, mean, lw=0.8, label="mean")
    if log:
        ax.set_yscale("log")
    ax.set_xlabel("time (s)")
    ax.set_ylabel("current (mA)")
    ax.set_title(title)
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)
    return t, mean


def brightness(out):
    rows = list(csv.DictReader(open(DATA / "current_by_brightness.csv")))
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for ch in ["red", "green", "blue", "cw", "ww"]:
        r = [x for x in rows if x["channel"] == ch and x["supply_v"] == "4.2"]
        ax.plot([float(x["brightness_pct"]) for x in r],
                [float(x["current_ma"]) for x in r], "o-", label=ch.upper())
    ax.set_xlabel("brightness (%)")
    ax.set_ylabel("battery current at 4.2 V (mA)")
    ax.set_title("Phoscon Hive: current vs. brightness")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "figures"
    outdir.mkdir(exist_ok=True)
    brightness(outdir / "brightness.png")
    trace("deepsleep_wake.csv.gz", outdir / "deepsleep_wake.png",
          "Deep sleep / wake-up sequence (log scale)", log=True)
    trace("off_no_sleep.csv.gz", outdir / "standby.png",
          "Standby, light off over Zigbee", bin_ms=100.0)
