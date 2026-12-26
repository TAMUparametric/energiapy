"""A model snapshot must not need to serialize Python bytecode for balances."""

import pickle

from energia import Location, Model, Periods, Resource


def test_balance_factories_round_trip_and_keep_lists_independent():
    model = Model()
    model.water = Resource()
    model.north, model.south, model.hour = Location(), Location(), Periods()
    restored = pickle.loads(pickle.dumps(model.balances))
    restored[model.water][model.north][model.hour].append(model.consume)
    assert restored[model.water][model.north][model.hour] == [model.consume]
    assert restored[model.water][model.south][model.hour] == []
    assert not model.balances
