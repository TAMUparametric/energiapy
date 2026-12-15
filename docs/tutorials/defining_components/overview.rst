.. _overview_components:

Overview
========

In :doc:`First Optimization Model <../getting_started/first_optimization_model>`
the wind farm had a capacity of 8 MW throughout the shift. Yet in the
first two hours of the original schedule it generated 2 and 5 MWh.
What changed, and which of these numbers can we add?

.. _scope:

What belongs in the model?
--------------------------

A ``Model`` brings the components of our system together. Let us start by
drawing a boundary around the supply site. The wind farm is inside. The
grid and the factory are outside.

.. _streams:

**What crosses the boundary?** Electricity is a ``Resource``. The amount we
take from the grid enters the site and the amount we deliver to the factory
leaves it. Inside the site the farm also produces electricity. All three
streams concern the same resource. We use a ``Currency`` to keep track of
what the purchases cost.

.. _operational:

**What happens inside?** A ``Process`` converts inputs into outputs. Our farm
uses wind to produce electricity. If we wanted to move electricity between
sites we could model a ``Transport``. To keep some for later we would need
``Storage``, with a charging process, a stored resource and a discharging
process.

**Where and when?** We use one default ``Location`` and four successive
hours. The site is the whole network. One shift is the horizon. The
:doc:`spatial <spatial>` and :doc:`temporal <temporal>` tutorials show how to
connect locations with a ``Linkage`` and how to relate different ``Periods``.

.. _game:

**Whose choices do we model?** Here the grid price and the factory's
requirements are given. We need only decide how to supply the factory.
A model with separate actors can identify each with a ``Player``.

.. _aspect:

What can change?
----------------

An **aspect** is a quantity that we model for a component. The same farm
has a ``capacity`` and an operating setpoint, ``operate``. Both are **states**.
We fix the first and let the optimizer choose the second. We can also
optimize the capacity in a design problem. It remains a state.

A **control** is an action that changes a state.

* ``setup`` and ``dismantle`` add to and remove installed capacity.
* ``rampup`` and ``rampdown`` increase and decrease the operating setpoint.

In our first model we chose the operating state directly. To limit how
quickly it can change, we will relate the states in consecutive hours to
the controls applied in the later hour.

Resource streams such as ``produce``, ``consume`` and ``release`` are also
states. So are the level in a store (``inventory``) and indicator streams
such as expenditure (``spend``). We can likewise track environmental,
social and economic consequences using ``Environ``, ``Social`` and ``Economic``
indicators.

.. _parameter:

The **parameters** are the data we supply. In hour 1 the available
fraction of the farm is 0.25 and demand is 4 MWh. The model determines
how much to purchase. At a price of 80 USD/MWh, buying 2 MWh costs
160 USD. Even when a parameter fixes a state by equality, we can still
distinguish the given demand from the delivery that satisfies it.

.. _disposition:

Which values have we selected?
------------------------------

A **sample** selects an aspect on a **domain**. The domain specifies
which points we mean. A sample can cover one point or many.
In the first model ``m.farm.operate(m.hour)`` selects the farm's operation
at the site in all four hours. The first value belongs to hour 1.

The **disposition** tells us what the indices stand for and in what order
to read them. Start with the component, space and time. For task
:math:`p`, location :math:`l` and hour :math:`t`, we write
:math:`\mathbf{opr}_{p,l,t}`. When we fix the farm and site we can write
:math:`\mathbf{opr}_t`. We have shortened the name. We still have four
values.

Now ask what we spent **on grid purchases**. The primary component is
the currency. After currency, location and time we append a pair
identifying the source aspect and its component. Here that pair is
``consume, power``. Further sources contribute further pairs. A mode
index, when needed, comes last.

For this expense the two views of the resolved domain are

.. code-block:: text

   domain.disposition
   ('primary', 'space', 'time', 'samples')

   domain.index
   [usd, l0, hour, consume, power]

The structural field ``samples`` contributes two objects to the expanded
index. For a purchase without further attribution the field can be
empty and contribute none. The default site is ``l0``. To form the
algebraic indices, ``domain.I`` can expand ``hour`` further into the shift
and the hour within it.

.. _measurement:

When can we add the values?
---------------------------

First identify the measurement basis of a value at one point.

* **Capacity.** The farm has the same 8 MW of installed capacity in both
  hours. Counting it twice would invent another farm.
* **Operation.** Here each value is the energy generated in one hour.
  The first two hours contribute 2 and 5 MWh, giving 7 MWh in all. If we
  had average rates in MW, we would first multiply each by its duration
  in hours.
* **Inventory.** Suppose a battery holds 3 MWh at the end of each of
  two hours. It holds 3 MWh at the second reading. If we pay 1 USD per
  MWh held at each reading, the two charges add up to 6 USD.

A ``Unit`` gives us a basis for :doc:`measurement <measurement>`.
The functions ``si_units`` and ``misc_units`` in ``energia.library.components``
include selected `SI units <https://www.nist.gov/pml/owm/metric-si/si-units>`_
and `US customary units <https://www.govinfo.gov/content/pkg/GOVPUB-C13-2aca3b6352009e0772f04a41c2011d3c/pdf/GOVPUB-C13-2aca3b6352009e0772f04a41c2011d3c.pdf>`_.

.. _constraint:

How do the quantities fit together?
-----------------------------------

We need five kinds of relationships to describe the farm with ramp limits.

#. A **bound** limits generation to the wind available in each hour.
   A **binding** can also fix a quantity, as we did with delivery.
#. A **conversion** tells us how much electricity the farm produces
   per unit of operation.
#. A **balance** requires generation and purchases to cover delivery
   in the same hour.
#. A **control equation** relates the change in operation to ramping
   up and down. For changes in capacity we use setup and dismantling.
#. A **mapping** adds the four hourly charges in USD to obtain the
   shift bill. Each hour occurs once and its charge already accounts
   for the energy purchased, so every weight is one.

.. _objective:

The **objective** tells us which feasible supply schedule to prefer.
We minimize the shift bill. In :doc:`Model Formulation
<../mathematical_program/formulation>` we will see why a limit on how
fast we can reduce generation in hour 4 can make us buy electricity
in hour 3.
