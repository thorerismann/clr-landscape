"""Command-line interface for clr-landscape."""

from __future__ import annotations

import argparse
from pathlib import Path

from clr_landscape.config import SimulationConfig
from clr_landscape.plotting import (
    plot_daily_infection,
    plot_infection_progression,
    summarize_results,
)
from clr_landscape.simulation import run_simulation


def _add_common_args(parser: argparse.ArgumentParser) -> None:
    """Add arguments shared by run and plot subcommands."""
    parser.add_argument(
        "--data-dir",
        type=str,
        default="data",
        help="Directory for output data (default: data)",
    )


def _build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        prog="clr-landscape",
        description="Coffee Leaf Rust landscape simulation",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # --- run ---
    run_parser = subparsers.add_parser("run", help="Run the simulation")
    run_parser.add_argument("--size", type=int, default=40, help="Grid size (default: 40)")
    run_parser.add_argument(
        "--cluster", type=float, default=0.4, help="Clustering parameter 0-1 (default: 0.4)"
    )
    run_parser.add_argument(
        "--proportions",
        type=float,
        nargs="+",
        default=[0.4, 0.6],
        help="Landscape proportions (default: 0.4 0.6)",
    )
    run_parser.add_argument(
        "--plants-per-cell", type=int, default=8, help="Plants per coffee cell (default: 8)"
    )
    run_parser.add_argument(
        "--num-runs", type=int, default=10, help="Number of runs (default: 10)"
    )
    run_parser.add_argument(
        "--num-days", type=int, default=365, help="Days per run (default: 365)"
    )
    _add_common_args(run_parser)

    # --- plot ---
    plot_parser = subparsers.add_parser("plot", help="Generate plots from results")
    plot_parser.add_argument(
        "--figures-dir",
        type=str,
        default="figures",
        help="Directory for figures (default: figures)",
    )
    _add_common_args(plot_parser)

    return parser


def main(argv: list[str] | None = None) -> None:
    """CLI entry point.

    Parameters
    ----------
    argv : list[str] or None
        Command-line arguments. Defaults to ``sys.argv[1:]``.
    """
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "run":
        config = SimulationConfig(
            size=args.size,
            cluster=args.cluster,
            proportions=args.proportions,
            plants_per_cell=args.plants_per_cell,
            num_runs=args.num_runs,
            num_days=args.num_days,
            data_dir=args.data_dir,
        )
        run_simulation(config)

    elif args.command == "plot":
        config_path = Path(args.data_dir) / "config.json"
        if not config_path.exists():
            parser.error(
                f"No config.json found in {args.data_dir}. Run the simulation first."
            )
        config = SimulationConfig.load(config_path)
        if hasattr(args, "figures_dir"):
            config.figures_dir = args.figures_dir
        Path(config.figures_dir).mkdir(exist_ok=True)
        print("Plotting infection progression maps...")
        plot_infection_progression(config)
        print("Plotting daily infection metrics...")
        plot_daily_infection(config)
        print("Summarizing results...")
        summarize_results(config)
        print(f"Figures saved to {config.figures_dir}/")
