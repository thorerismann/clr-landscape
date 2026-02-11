"""Neutral landscape generation."""

from __future__ import annotations

import pandas as pd
from nlmpy import nlmpy

from clr_landscape.config import SimulationConfig


def make_landscape(config: SimulationConfig) -> pd.DataFrame:
    """Generate a neutral landscape model and classify cells.

    Uses ``nlmpy.randomClusterNN`` to create a grid, then classifies
    cells into coffee (True) vs non-coffee (False) based on the
    configured proportions.

    Parameters
    ----------
    config : SimulationConfig
        Simulation configuration providing ``size``, ``cluster``,
        and ``proportions``.

    Returns
    -------
    pd.DataFrame
        Boolean DataFrame where True indicates a coffee cell.
    """
    landscape = nlmpy.randomClusterNN(
        config.size, config.size, config.cluster, "8-neighbourhood"
    )
    landscape = pd.DataFrame(nlmpy.classifyArray(landscape, config.proportions))
    landscape = landscape.astype(bool)
    return landscape
