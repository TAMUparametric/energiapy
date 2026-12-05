"""Export the full Energia model once for a memory-efficient validation sweep.

The returned MPS is the model's ordinary Gana export. Labels preserve the
physical decisions, optional process binaries and exact GWP coefficients.
"""

import argparse
import json
import runpy
from pathlib import Path

from gana import inf

EXAMPLE = Path(__file__).parents[2] / "examples/case_studies/scope_three_emissions.py"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    args = parser.parse_args()
    study = runpy.run_path(str(EXAMPLE))["build"]()
    args.work.mkdir(parents=True, exist_ok=True)
    study.model.program.mps(str(args.work / "port"))

    def labels(samples):
        return {
            name: [variable.mps() for variable in sample.V()]
            for name, sample in samples.items()
        }

    record = {
        field: labels(getattr(study, field))
        for field in ("capacity", "production", "consumption", "discharge", "materials")
    }
    record["binaries"] = {
        name: sample.X()[0].mps() for name, sample in study.capacity.items()
    }
    record["gwp"] = {
        "V" + str(index): value for index, value in inf(study.emissions).matrix.items()
    }
    (args.work / "port-labels.json").write_text(json.dumps(record))
    print(
        json.dumps(
            {
                "variables": len(study.model.program.variables),
                "rows": len(study.model.program.constraints),
                "daily_demand_rows": len(study.model.program.daily_demand),
            }
        )
    )


if __name__ == "__main__":
    main()
