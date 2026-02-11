"""Plotting functions for CLR simulation results."""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from clr_landscape.config import SimulationConfig


def plot_infection_progression(config: SimulationConfig) -> None:
    """Plot infection maps at days 0, 120, 240, 360 for all runs.

    Reads intermediate map CSVs saved during the simulation and
    generates 4-panel figures showing landscape state over time.

    Parameters
    ----------
    config : SimulationConfig
        Simulation configuration (reads ``data_dir``, ``figures_dir``,
        ``proportions``, ``cluster``, ``num_runs``).
    """
    cmap = mpl.colors.ListedColormap(["#8dd3c7", "#ffffb3", "#bebada"])
    bounds = [-1, 0.9, 1.9, 2.9]
    norm = mpl.colors.BoundaryNorm(bounds, cmap.N)
    snapshot_days = [0, 120, 240, 360]

    for z in range(config.num_runs):
        figs = []
        for d in snapshot_days:
            path = f"{config.data_dir}/map-{d}-{z}-{config.proportions}-{config.cluster}.csv"
            figs.append(np.genfromtxt(path, delimiter=","))

        fig, axs = plt.subplots(4, 1)
        for idx, ax in enumerate(axs):
            ax.imshow(figs[idx], interpolation="none", aspect=1, cmap=cmap, norm=norm)
            ax.set_yticklabels([])
            ax.set_xticklabels([])
            if idx == 0:
                ax.set_title(f"{config.proportions}, {config.cluster}")
        plt.savefig(
            f"{config.figures_dir}/infection_progression_{z}_{config.proportions}_{config.cluster}.png"
        )
        plt.close(fig)


def plot_daily_infection(config: SimulationConfig) -> None:
    """Plot daily infection metrics across all runs.

    Generates line plots for infected cells, infection score, and
    infected plants.

    Parameters
    ----------
    config : SimulationConfig
        Simulation configuration.
    """
    frames = []
    for i in range(config.num_runs):
        path = f"{config.data_dir}/results-{i}-{config.proportions}-{config.cluster}.csv"
        a = pd.read_csv(path)
        a = a.set_index("day")
        a = a[["infection_score", "infected_cells", "infected_plants"]]
        a["run"] = i
        frames.append(a)
    final = pd.concat(frames, axis=0)

    for col, label in [
        ("infected_cells", "infected-cells"),
        ("infection_score", "infection-score"),
        ("infected_plants", "infected-plants"),
    ]:
        sns.lineplot(data=final, x="day", y=col, hue="run")
        plt.title(f"{config.proportions}, {config.cluster}")
        plt.savefig(
            f"{config.figures_dir}/{label}-{config.proportions}-{config.cluster}.png"
        )
        plt.close()


def summarize_results(config: SimulationConfig) -> None:
    """Summarize end-of-simulation infection statistics.

    Reads day-360 maps and computes infection percentages, then
    saves top/bottom 10 results to CSV.

    Parameters
    ----------
    config : SimulationConfig
        Simulation configuration.
    """
    mylist = []
    for z in range(config.num_runs):
        path = f"{config.data_dir}/map-360-{z}-{config.proportions}-{config.cluster}.csv"
        data = np.genfromtxt(path, delimiter=",")
        unique, counts = np.unique(data, return_counts=True)
        mydata = dict(zip(unique, counts))
        trees = mydata.get(0, 0) - 2
        uninfected = mydata.get(1, 0) - 2
        infected = mydata.get(2, 0) - 2
        total_cafe = infected + uninfected
        if total_cafe > 0:
            infected_percent = infected / total_cafe
            uninfected_percent = uninfected / total_cafe
        else:
            infected_percent = 0.0
            uninfected_percent = 0.0
        grid_total = config.size * config.size
        tree_percent = trees / grid_total
        total_cafe_percent = total_cafe / grid_total
        mylist.append([
            trees,
            uninfected,
            infected,
            total_cafe,
            infected_percent,
            uninfected_percent,
            tree_percent,
            total_cafe_percent,
            config.proportions[0],
            config.cluster,
            z,
        ])

    df = pd.DataFrame(
        mylist,
        columns=[
            "trees",
            "uninfected",
            "infected",
            "total_cafe",
            "infected_percent",
            "uninfected_percent",
            "tree_percent",
            "total_cafe_percent",
            "proportions",
            "clustering",
            "run",
        ],
    )

    bottom = df.sort_values("uninfected_percent", ascending=True).head(10)
    bottom = bottom[
        ["uninfected_percent", "tree_percent", "infected_percent", "proportions", "clustering"]
    ].round(2)
    bottom.to_csv(f"{config.data_dir}/bottom.csv")

    top = df.sort_values("uninfected_percent", ascending=False).head(10)
    top = top[
        ["uninfected_percent", "tree_percent", "infected_percent", "proportions", "clustering"]
    ].round(2)
    top.to_csv(f"{config.data_dir}/top.csv")
