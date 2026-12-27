"""Explicit physical relations must never leak across simultaneous requests."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from energia.units import convert, kg, m3


def without_density():
    with pytest.raises(ValueError):
        convert(100, m3, kg)


def test_concurrent_densities_are_local_even_after_failure():
    barrier = Barrier(3, timeout=15)

    def request(density):
        mass = 100 * m3 * density * kg / m3
        barrier.wait()
        try:
            return mass.to(kg).magnitude.item()
        finally:
            barrier.wait()

    without_density()
    with ThreadPoolExecutor(max_workers=2) as pool:
        for _ in range(2):
            runs = [pool.submit(request, density) for density in (800, 1000)]
            barrier.wait()
            try:
                without_density()
            finally:
                barrier.wait()
            assert [run.result() for run in runs] == [80000, 100000]
            without_density()
