import pytest

from energia import Model, Unit


@pytest.fixture
def m():
    m_ = Model()
    m_.mw = Unit(label='Megawatt')
    m_.kw = m_.mw / 1000
    m_.g = Unit(label='Gram')
    m_.kg = 1000 * m_.g
    m_.ton = m_.kg * 1000
    m_.mton = m_.ton * 1000
    m_.km = Unit(label='Kilometre')
    m_.mile = m_.km * 1.609344
    m_.acre = Unit(label='Acre')
    return m_


def test_basis(m):
    assert m.kw.basis == m.mw
    assert m.kw.times == 1 / 1000
    assert m.mw.basis is None
    assert m.mw.times == 1
    assert m.g.basis is None
    assert m.g.times == 1
    assert m.kg.basis == m.g
    assert m.kg.times == 1000
    assert m.ton.basis == m.g
    assert m.ton.times == 1000000
    assert m.mton.basis == m.g
    assert m.mton.times == 1000000000
    assert m.ton.howmany(m.g) == 1000000
    assert m.g.howmany(m.ton) == 1e-6
    assert m.kg.howmany(m.g) == 1000
    assert m.kg.howmany(m.ton) == 0.001
    assert m.ton.howmany(m.kg) == 1000.0
    assert m.ton.howmany(m.g) == 1000000
    assert m.g.howmany(m.kg) == 0.001
    assert m.g.howmany(m.ton) == 1e-6
    assert m.g.howmany(m.mton) == 1e-9
    assert m.kg.howmany(m.ton) == 0.001
    assert m.km.howmany(m.mile) == 1 / 1.609344
    assert m.mile.howmany(m.km) == 1.609344

    with pytest.raises(ValueError):
        m.g.howmany(m.acre)

    assert m.mw / m.kw == 1000

    b = m.mw / 5
    assert b.basis is m.mw
    assert b.times == 0.2
    assert b.label == 'Megawatt/5'
    assert b.name == ''
    assert b.howmany(m.kw) == 200

    with pytest.raises(TypeError):
        m.mw * "1111"
