"""The saved and independently solved cases share a physical time axis."""

import json

import numpy as np
import pytest
from gana import plotting

from tools.industrial_dispatch import (
    CASES,
    comparison,
    dispatch,
    from_model,
    saved_data,
)

from .application_notebooks import run_application


def test_industrial_models_match_all_stored_contributions(tmp_path, monkeypatch):
    hub = run_application("industrial_energy_hub", tmp_path, monkeypatch)
    data = saved_data()
    for case in CASES.values():
        figure = from_model(hub[case + "_gas"])
        expected = dispatch(data["supplies_" + case], data["loads"])
        for (panel,), (saved,) in zip(figure.rows, expected.rows, strict=True):
            assert len(panel.data) == 3
            for row, reference in zip(panel.data, saved.data, strict=True):
                assert row.key == reference.key
                assert row.unit == "MWh"
                assert row.x == row.coordinates == (1, 2, 3, 4)
                np.testing.assert_allclose(
                    row.values, reference.values, atol=1e-8, rtol=0
                )
        assert hub[case]["cost"] == pytest.approx(data[case]["cost"], abs=1e-6)


def test_industrial_example_rejects_modified_source(tmp_path):
    record = {"full_precision_data": {"sha256": "changed"}}
    metadata = {"figures": {"industrial_dispatch": record}}
    (tmp_path / "provenance.json").write_text(json.dumps(metadata), encoding="utf-8")
    (tmp_path / "industrial_dispatch-data.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="provenance"):
        saved_data(tmp_path)


def test_interactive_export_is_optional(tmp_path):
    if not hasattr(plotting, "interactive"):
        with pytest.raises(RuntimeError, match="gana.plotting.interactive"):
            comparison()
        return
    path = comparison().save(tmp_path / "dispatch.html")
    html = path.read_text(encoding="utf-8")
    for text in ("25 CU/MWh", "90 CU/MWh", "1,339.934 CU", "3,926.667 CU"):
        assert text in html
