"""Simulation loop: daily progression, intermediate saves, and returns."""

from __future__ import annotations

import numpy as np
import pandas as pd

from clr_landscape.config import SimulationConfig
from clr_landscape.infection import (
    global_infection,
    initial_infection,
    neighbor_cell_infection,
    within_cell_infection,
)
from clr_landscape.landscape import make_landscape
from clr_landscape.plant import Plant
from clr_landscape.weather import weather_effects


def each_day(
    myplants: list[Plant], day: int, config: SimulationConfig
) -> list[float]:
    """Simulate a single day: progress infections and spread based on weather.

    Parameters
    ----------
    myplants : list[Plant]
        All plants in the simulation.
    day : int
        Current day number.
    config : SimulationConfig
        Simulation configuration.

    Returns
    -------
    list[float]
        ``[infectivity_score, infected_cells, infected_plants, day]``.
    """
    weather = weather_effects(day, config)
    inf_plants = [x for x in myplants if x.infection > 0.0001]

    for x in inf_plants:
        x.progression(config)
    for x in inf_plants:
        x.define_infectivity(config)

    if weather[0]:
        inf_grid = set(x.grid for x in inf_plants)
        grid_scores = []
        for cell in inf_grid:
            grid_infection_score = within_cell_infection(cell, myplants, config)
            grid_scores.append(grid_infection_score)
        if weather[1]:
            for score in grid_scores:
                neighbor_cell_infection(score, myplants, config)
            if weather[2]:
                global_infection(grid_scores, myplants, config)

    infectivity_score = sum(x.infectivity for x in myplants)
    infected_grid_cells = len(
        set(x.grid for x in myplants if x.infection > 0.001)
    )
    infected_plants = len([x for x in myplants if x.infection > 0.001])
    return [infectivity_score, infected_grid_cells, infected_plants, day]


def save_intermediate_infected(
    myplants: list[Plant],
    landscape: pd.DataFrame,
    day: int,
    run: int,
    config: SimulationConfig,
) -> None:
    """Save intermediate infection maps to CSV.

    Parameters
    ----------
    myplants : list[Plant]
        All plants in the simulation.
    landscape : pd.DataFrame
        Boolean DataFrame of the landscape grid.
    day : int
        Current day number.
    run : int
        Simulation run identifier.
    config : SimulationConfig
        Simulation configuration.
    """
    infected = set(x.grid for x in myplants if x.infection > 0.0001)
    landscaped = landscape * 1
    for index, row in landscaped.iterrows():
        for column in range(config.size):
            if (index, column) in infected:
                row[column] = 2
    path = (
        f"{config.data_dir}/map-{day}-{run}-{config.proportions}-{config.cluster}.csv"
    )
    landscaped.to_csv(path)


def calculate_returns(
    myplants: list[Plant], config: SimulationConfig
) -> float:
    """Calculate total coffee berry production across all plants.

    Parameters
    ----------
    myplants : list[Plant]
        All plants in the simulation.
    config : SimulationConfig
        Simulation configuration.

    Returns
    -------
    float
        Total production value.
    """
    for x in myplants:
        x.get_production(config)
    return sum(x.production for x in myplants)


def run_simulation(config: SimulationConfig) -> None:
    """Execute the full CLR simulation.

    Generates a landscape, populates it with plants, runs infection
    dynamics for the configured number of days and runs, and writes
    results to CSV files.

    Parameters
    ----------
    config : SimulationConfig
        Simulation configuration.
    """
    config.save()

    # Bug fix: declare returns before loop so all runs are captured
    returns: list[tuple[float, int]] = []

    for z in range(config.num_runs):
        print(f"Starting run {z}")
        landscape = make_landscape(config)

        cafe = []
        for index, row in landscape.iterrows():
            for column in range(config.size):
                if row[column]:
                    cafe.append((index, column))

        plants = []
        for cell in cafe:
            for j in range(config.plants_per_cell):
                plants.append(Plant(grid=cell, plant=j))

        initial_infection(plants, config)

        daily_results = []
        for day in range(config.num_days):
            daily_results.append(each_day(plants, day, config))
            if day % 120 == 0:
                save_intermediate_infected(plants, landscape, day, z, config)
                print(f"  reached day {day}")

        coffee_cherries = np.floor(calculate_returns(plants, config))
        returns.append((coffee_cherries, config.num_runs))

        results = pd.DataFrame(daily_results)
        results.columns = [
            "infection_score",
            "infected_cells",
            "infected_plants",
            "day",
        ]
        results.to_csv(
            f"{config.data_dir}/results-{z}-{config.proportions}-{config.cluster}.csv"
        )

    returns_df = pd.DataFrame(returns)
    returns_df.to_csv(
        f"{config.data_dir}/returns-{config.proportions}-{config.cluster}.csv"
    )
