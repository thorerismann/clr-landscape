"""Simulation configuration dataclass."""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path


@dataclass
class SimulationConfig:
    """All parameters for a CLR landscape simulation.

    Parameters are split into user-configurable settings (landscape shape,
    simulation scale, output paths) and model constants (plant biology,
    weather probabilities, disease dynamics) that are rarely changed.

    Parameters
    ----------
    size : int
        X and Y size of the grid.
    cluster : float
        Clustering parameter (0-1) for the neutral landscape model.
    proportions : list[float]
        Proportions of coffee vs non-coffee in the landscape.
    plants_per_cell : int
        Number of plants placed in each coffee cell.
    num_runs : int
        Number of simulation runs.
    num_days : int
        Number of days per simulation run.
    data_dir : str
        Directory for output CSV files.
    figures_dir : str
        Directory for output figures.
    max_production : int
        Typical production of coffee beans per plant.
    resistance : float
        Base resistance of the plant (1 = no extra resistance).
    production : float
        Base production percentage (1 = 100%).
    weather_within_cell_dry : float
        Probability of within-cell infection in dry conditions.
    weather_within_cell_wet : float
        Probability of within-cell infection in wet conditions.
    weather_adj : float
        Probability of infection spreading to adjacent cells.
    weather_cluster : float
        Probability of infection spreading beyond adjacent cells.
    days : float
        Daily progression increment (1/365).
    progression_cutoff : list[int]
        Infection progression cutoffs in days.
    progression_scaling : list[int]
        Scaling factors for infection progression at cutoffs.
    """

    # --- User-configurable ---
    size: int = 40
    cluster: float = 0.4
    proportions: list[float] = field(default_factory=lambda: [0.4, 0.6])
    plants_per_cell: int = 8
    num_runs: int = 10
    num_days: int = 365
    data_dir: str = "data"
    figures_dir: str = "figures"

    # --- Model constants ---
    max_production: int = 4000
    resistance: float = 1.0
    production: float = 1.0
    weather_within_cell_dry: float = 0.2
    weather_within_cell_wet: float = 0.7
    weather_adj: float = 0.6
    weather_cluster: float = 0.05
    days: float = 1 / 365
    progression_cutoff: list[int] = field(default_factory=lambda: [20, 40, 60, 120])
    progression_scaling: list[int] = field(default_factory=lambda: [1, 4, 8, 16])

    def __post_init__(self) -> None:
        """Validate configuration and create output directories."""
        if self.size < 1:
            raise ValueError(f"size must be >= 1, got {self.size}")
        if not 0 <= self.cluster <= 1:
            raise ValueError(f"cluster must be in [0, 1], got {self.cluster}")
        if not self.proportions or abs(sum(self.proportions) - 1.0) > 1e-6:
            raise ValueError(f"proportions must sum to 1, got {self.proportions}")
        Path(self.data_dir).mkdir(exist_ok=True)
        Path(self.figures_dir).mkdir(exist_ok=True)

    def save(self, path: Path | None = None) -> Path:
        """Serialize config to JSON in the data directory.

        Parameters
        ----------
        path : Path or None
            File path. Defaults to ``<data_dir>/config.json``.

        Returns
        -------
        Path
            Path to the saved file.
        """
        if path is None:
            path = Path(self.data_dir) / "config.json"
        path.write_text(json.dumps(asdict(self), indent=2))
        return path

    @classmethod
    def load(cls, path: Path) -> SimulationConfig:
        """Deserialize config from a JSON file.

        Parameters
        ----------
        path : Path
            Path to a ``config.json`` file.

        Returns
        -------
        SimulationConfig
            Loaded configuration.
        """
        data = json.loads(path.read_text())
        return cls(**data)
