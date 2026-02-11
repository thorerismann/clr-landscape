"""Coffee plant dataclass with infection dynamics."""

from __future__ import annotations

from dataclasses import dataclass

from clr_landscape.config import SimulationConfig


@dataclass
class Plant:
    """A coffee plant in a specific grid cell.

    Tracks infection level, production, resistance, and infectivity
    over time.

    Parameters
    ----------
    grid : tuple[int, int]
        Location of plant in grid cell (row, column).
    plant : int
        ID of plant within its grid cell.
    infection : float
        Level of infection (0 to 1).
    infectivity : float
        Level of infectivity based on infection.
    production : float
        Production multiplier (0 to 1).
    resistance : float
        Resistance to CLR; slows spread.
    cost : int
        Cost associated with the plant.
    """

    grid: tuple[int, int] = (0, 0)
    plant: int = 0
    infection: float = 0.0
    infectivity: float = 0.0
    production: float = 1.0
    resistance: float = 1.0
    cost: int = 100

    def progression(self, config: SimulationConfig) -> None:
        """Progress the infection level based on cutoffs and scaling factors.

        Caps infection at 1.

        Parameters
        ----------
        config : SimulationConfig
            Simulation configuration providing progression parameters.
        """
        if 0 < self.infection < 1:
            for cutoff, scaling in zip(
                config.progression_cutoff, config.progression_scaling
            ):
                if self.infection < cutoff * config.days:
                    self.infection += scaling * config.days * self.resistance
                    break
            else:
                self.infection += 20 * config.days * self.resistance
        if self.infection > 1:
            self.infection = 1.0

    def get_production(self, config: SimulationConfig) -> None:
        """Calculate coffee berry production based on infection level.

        Parameters
        ----------
        config : SimulationConfig
            Simulation configuration providing ``max_production``.
        """
        self.production = (1 - 0.5 * self.infection) * config.max_production

    def define_infectivity(self, config: SimulationConfig) -> float:
        """Define infectivity based on infection level and latency period.

        Parameters
        ----------
        config : SimulationConfig
            Simulation configuration providing ``days``.

        Returns
        -------
        float
            Updated infectivity value.
        """
        if self.infection < 20 * config.days:
            self.infectivity = 0.0
        else:
            self.infectivity = self.infection
        return self.infectivity
