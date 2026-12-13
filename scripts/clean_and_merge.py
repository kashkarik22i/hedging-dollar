"""Clean the raw market data and merge it into one monthly dataset."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


START_MONTH = pd.Period("1999-01", freq="M")
END_MONTH = pd.Period("2026-11", freq="M")


def _read_monthly_msci(path: Path) -> pd.DataFrame:
    data = pd.read_csv(path, usecols=["Date", "MSCI World"])
    data["month"] = pd.to_datetime(data["Date"], format="%m/%Y").dt.to_period("M")
    data = data.rename(columns={"MSCI World": "msci"})[["month", "msci"]]
    return data.drop_duplicates("month", keep="last")


def _read_month_end_rate(path: Path, date_column: str, value_column: str, output_name: str) -> pd.DataFrame:
    data = pd.read_csv(path, usecols=[date_column, value_column], na_values=["N/A", ""])
    data["date"] = pd.to_datetime(data[date_column], errors="coerce")
    data[output_name] = pd.to_numeric(data[value_column], errors="coerce")
    data = data.dropna(subset=["date", output_name])
    data["month"] = data["date"].dt.to_period("M")
    data = data.sort_values("date").groupby("month", as_index=False).tail(1)
    return data[["month", output_name]].reset_index(drop=True)


def clean_and_merge(
    raw_dir: Path = Path("data/raw"),
    output_path: Path = Path("data/output/merged_monthly.csv"),
) -> pd.DataFrame:
    """Create the complete monthly dataset from the three raw source files."""
    msci = _read_monthly_msci(raw_dir / "msci_world.csv")
    spot = _read_month_end_rate(raw_dir / "spot_rate.csv", "date", "close", "spot")
    future = _read_month_end_rate(raw_dir / "futures_rate.csv", "Date", "USD", "future")

    data = msci.merge(spot, on="month", how="inner").merge(future, on="month", how="inner")
    data = data.loc[data["month"].between(START_MONTH, END_MONTH)].sort_values("month")

    expected_months = pd.period_range(START_MONTH, END_MONTH, freq="M")
    data = data.set_index("month").reindex(expected_months).rename_axis("month").dropna()
    if data.empty or data.index[0] != START_MONTH:
        raise ValueError("No complete data is available for the required January 1999 start month.")

    data["msci"] = data["msci"] * (100 / data.loc[START_MONTH, "msci"])
    output = data.reset_index()
    output["date"] = output["month"].dt.strftime("%Y-%m")
    output = output[["date", "spot", "future", "msci"]]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(output_path, index=False, float_format="%.10g")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw"))
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/output/merged_monthly.csv"),
    )
    args = parser.parse_args()

    output = clean_and_merge(args.raw_dir, args.output)
    print(f"Wrote {len(output)} monthly rows to {args.output}")
    print(f"Range: {output['date'].iloc[0]} to {output['date'].iloc[-1]}")


if __name__ == "__main__":
    main()
