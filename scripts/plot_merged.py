"""Plot the merged rates and MSCI indices using two y-axes."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def plot_merged(
    input_path: Path = Path("data/output/merged_monthly.csv"),
    output_path: Path = Path("data/output/merged_monthly.png"),
) -> None:
    """Create a two-axis plot from the merged monthly dataset."""
    data = pd.read_csv(input_path, parse_dates=["date"])
    data["msci_eur"] = data["msci"] / data["spot"]

    fig, rates_axis = plt.subplots(figsize=(13, 7))
    index_axis = rates_axis.twinx()

    rates_axis.plot(data["date"], data["spot"], label="Spot", color="tab:blue")
    rates_axis.plot(data["date"], data["future"], label="Future", color="tab:orange")
    index_axis.plot(data["date"], data["msci"], label="MSCI", color="tab:green")
    index_axis.plot(
        data["date"],
        data["msci_eur"],
        label="MSCI in EUR",
        color="tab:red",
    )

    rates_axis.set_xlabel("Month")
    rates_axis.set_ylabel("Rates (EUR/USD)")
    index_axis.set_ylabel("Index value")
    rates_axis.set_title("Monthly Rates and MSCI World Index")
    rates_axis.grid(True, alpha=0.25)

    rate_handles, rate_labels = rates_axis.get_legend_handles_labels()
    index_handles, index_labels = index_axis.get_legend_handles_labels()
    rates_axis.legend(
        rate_handles + index_handles,
        rate_labels + index_labels,
        loc="upper left",
    )
    fig.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/output/merged_monthly.csv"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/output/merged_monthly.png"),
    )
    args = parser.parse_args()
    plot_merged(args.input, args.output)
    print(f"Wrote plot to {args.output}")


if __name__ == "__main__":
    main()
