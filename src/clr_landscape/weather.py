"""Weather effects on infection spread."""

from __future__ import annotations

import random

from clr_landscape.config import SimulationConfig


def weather_effects(day: int, config: SimulationConfig) -> list[bool]:
    """Determine weather conditions for infection spread on a given day.

    Returns three booleans indicating whether infection can spread:
    1. Within the same cell
    2. To adjacent cells
    3. Globally across the landscape

    Parameters
    ----------
    day : int
        Current day of the simulation.
    config : SimulationConfig
        Simulation configuration providing weather probabilities.

    Returns
    -------
    list[bool]
        ``[within_cell, adjacent, global_spread]``.
    """
    if day < 180:
        cell = random.uniform(0, 1) < config.weather_within_cell_dry
    else:
        cell = random.uniform(0, 1) < config.weather_within_cell_wet

    adjacent = False
    global_spread = False

    if cell:
        adjacent = random.uniform(0, 1) < config.weather_adj
        if adjacent:
            global_spread = random.uniform(0, 1) < config.weather_cluster

    return [cell, adjacent, global_spread]
