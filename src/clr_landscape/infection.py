"""Infection mechanics: within-cell, neighbor, and global spread."""

from __future__ import annotations

import random

from clr_landscape.config import SimulationConfig
from clr_landscape.plant import Plant


def get_neighbors(grid: tuple[int, int]) -> list[tuple[int, int]]:
    """Compute the 8-neighbourhood of a grid cell.

    Parameters
    ----------
    grid : tuple[int, int]
        (row, column) coordinates.

    Returns
    -------
    list[tuple[int, int]]
        Coordinates of the 8 surrounding cells.
    """
    r, c = grid
    return [
        (r + 1, c + 1),
        (r, c + 1),
        (r - 1, c + 1),
        (r - 1, c),
        (r - 1, c - 1),
        (r, c - 1),
        (r + 1, c - 1),
        (r + 1, c),
    ]


def get_gridscore(
    gridsquare: tuple[int, int], myplants: list[Plant]
) -> float:
    """Calculate total infectivity score of a grid cell.

    Parameters
    ----------
    gridsquare : tuple[int, int]
        Grid cell coordinates.
    myplants : list[Plant]
        All plants in the simulation.

    Returns
    -------
    float
        Sum of infectivity for all infected plants in the cell.
    """
    return sum(x.infectivity for x in myplants if x.grid == gridsquare)


def within_cell_infection(
    gridsquare: tuple[int, int],
    myplants: list[Plant],
    config: SimulationConfig,
) -> tuple[tuple[int, int], float]:
    """Infect a healthy plant within the same cell if score is high enough.

    Parameters
    ----------
    gridsquare : tuple[int, int]
        Grid cell coordinates.
    myplants : list[Plant]
        All plants in the simulation.
    config : SimulationConfig
        Simulation configuration providing ``days``.

    Returns
    -------
    tuple[tuple[int, int], float]
        (grid cell coordinates, infection score).
    """
    infection_score = get_gridscore(gridsquare, myplants)
    plants_in_cell_healthy = [
        x for x in myplants if x.infection < 0.001 and x.grid == gridsquare
    ]
    if len(plants_in_cell_healthy) > 0 and infection_score >= 0.4:
        plants_in_cell_healthy[0].infection = config.days
    return (gridsquare, infection_score)


def neighbor_cell_infection(
    gridscore: tuple[tuple[int, int], float],
    myplants: list[Plant],
    config: SimulationConfig,
) -> None:
    """Infect one plant in an adjacent cell based on infection score.

    Parameters
    ----------
    gridscore : tuple[tuple[int, int], float]
        (grid cell coordinates, infection score).
    myplants : list[Plant]
        All plants in the simulation.
    config : SimulationConfig
        Simulation configuration providing ``days``.
    """
    neighbors = get_neighbors(gridscore[0])
    healthy_neighbors = [
        x for x in myplants if x.grid in neighbors and x.infection < 0.0001
    ]
    if gridscore[1] < 0.6 or len(healthy_neighbors) < 1:
        return
    a = max(1, random.randint(0, len(healthy_neighbors)))
    if random.uniform(0, 1) < 0.8:
        healthy_neighbors[a - 1].infection = config.days


def global_infection(
    grid_scores: list[tuple[tuple[int, int], float]],
    myplants: list[Plant],
    config: SimulationConfig,
) -> None:
    """Spread infection globally under extreme weather conditions.

    Parameters
    ----------
    grid_scores : list[tuple[tuple[int, int], float]]
        List of (grid cell, infection score).
    myplants : list[Plant]
        All plants in the simulation.
    config : SimulationConfig
        Simulation configuration providing ``days``.
    """
    total_score = sum(x[1] for x in grid_scores)
    healthy = [x for x in myplants if x.infection < 0.0001]
    if len(healthy) > 100 and total_score >= 0.5:
        for _ in range(3):
            idx = random.randint(0, len(healthy) - 1)
            healthy[idx].infection = config.days


def initial_infection(
    myplants: list[Plant], config: SimulationConfig
) -> None:
    """Randomly infect one plant and one plant in an adjacent cell.

    Parameters
    ----------
    myplants : list[Plant]
        All plants in the simulation.
    config : SimulationConfig
        Simulation configuration providing ``days``.
    """
    # Bug fix: use len(myplants) - 1 to avoid IndexError
    a = random.randint(0, len(myplants) - 1)
    seed_plant = myplants[a]
    seed_plant.infection = config.days
    neighbor_cells = get_neighbors(seed_plant.grid)
    neighbors = [x for x in myplants if x.grid in neighbor_cells]
    if neighbors:
        c = random.randint(0, len(neighbors) - 1)
        neighbors[c].infection = config.days
