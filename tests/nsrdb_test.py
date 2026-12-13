import sys


def test_nsrdb_remains_optional_for_energia_users(monkeypatch, caplog):
    monkeypatch.setitem(sys.modules, "h5pyd", None)

    from energia.utils.nsrdb import fetch_nsrdb_data

    result = fetch_nsrdb_data(["dni"], 2024, (30.0, -95.0), resolution="hourly")
    assert result is None
    assert "h5pyd" in caplog.text
