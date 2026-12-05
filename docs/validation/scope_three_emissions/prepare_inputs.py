"""Reproduce the public notebook's 8760-hour profiles from its pinned raw files.

Requires pandas and openpyxl. Raw files remain unchanged. The original outlier
masking, row order, maximum normalization, and gas-price scaling are retained.
"""

import argparse
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

FILES = {
    "electricity": (
        "Historical electricity prices/2023 Historical electricity prices.xlsx",
        "b8486f13e368c811823e03dcb3c82c151ee2b077137489a4c790b64cff7eddda",
    ),
    "renewables": (
        "Historical Renewable availability/2023 Wind and Solar data.xlsx",
        "ae95bcd32aba16360c47023c2d3e7a808de91aecfa2176263f3918dcf1bee253",
    ),
    "gas": (
        "Historical natural gas prices/Natural gas historical data.csv",
        "f5ab25b606251caffe2d1de42b36a066887587c034eff120925eee30abe5f3ea",
    ),
}


def prepare(source):
    """Return effective hourly coefficients, with raw workbook rows left in source order."""
    paths = {}
    for name, (relative, expected) in FILES.items():
        path = source / relative
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Original input checksum differs: {relative}")
        paths[name] = path
    prices = pd.concat(
        pd.read_excel(paths["electricity"], sheet_name=None).values(), ignore_index=True
    )
    raw = prices.loc[
        prices["Settlement Point"] == "HB_HOUSTON", "Settlement Point Price"
    ].reset_index(drop=True)
    filtered = raw.to_frame()
    filtered = filtered.mask(np.abs(filtered - filtered.mean()) > 2 * filtered.std())
    filtered = filtered.fillna(filtered.mean()).iloc[:, 0]
    gas = pd.read_csv(paths["gas"])[
        ["Henry Hub Natural Gas Spot Price (Dollars per Million Btu)"]
    ]
    gas = gas.reindex(gas.index.repeat(30)).iloc[:8760]
    gas = gas.mask(np.abs(gas - gas.mean()) > 3 * gas.std())
    gas = gas.fillna(gas.mean()).iloc[:, 0]
    solar = pd.read_excel(paths["renewables"], sheet_name="Solar Data")["PV_Final"]
    wind = pd.read_excel(paths["renewables"], sheet_name="Wind Data")["ERCOT.WIND.GEN"]
    # The notebook uses the unfiltered price maximum as the Resource nominal.
    return pd.DataFrame(
        {
            "electricity": filtered.to_numpy() / filtered.max() * raw.max(),
            "gas": gas.to_numpy() / 20,
            "solar": solar.to_numpy() / solar.max(),
            "wind": wind.to_numpy() / wind.max(),
        }
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source", type=Path, required=True, help="Pinned Scope-3-Assessment checkout"
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    frame = prepare(args.source)
    if frame.shape != (8760, 4) or not np.isfinite(frame.to_numpy()).all():
        raise ValueError("The original inputs do not produce a complete finite year")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    data = frame.to_csv(index=False).encode()
    args.output.write_bytes(
        gzip.compress(data, mtime=0) if args.output.suffix == ".gz" else data
    )
    print(
        json.dumps(
            {
                "rows": len(frame),
                "columns": frame.columns.tolist(),
                "sha256": hashlib.sha256(args.output.read_bytes()).hexdigest(),
            }
        )
    )


if __name__ == "__main__":
    main()
