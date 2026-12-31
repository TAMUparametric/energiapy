API
===

.. container:: energia-page-lead

   Find the objects used to describe an energy system, build its
   optimization model, and inspect the result.

For a guided introduction, start with the :doc:`Tutorials <tutorials/index>`.
The reference below groups the main entry points by the work they do.

Create a system
---------------

.. container:: energia-reference-list

   :class:`~energia.represent.model.Model`
      Own the system, formulate the optimization problem, and solve it.

   :class:`~energia.components.commodities.resource.Resource`
      Define a resource such as electricity, water, or hydrogen.

   :class:`~energia.components.operations.process.Process`
      Represent a process that consumes and produces resources.

   :class:`~energia.components.spatial.location.Location`
      Place components at a site and give resource balances a location.

Connect time and locations
--------------------------

.. container:: energia-reference-list

   :class:`~energia.components.temporal.periods.Periods` and :class:`~energia.components.temporal.scales.TemporalScales`
      Define periods and the temporal scales to which they belong.

   :class:`~energia.components.operations.storage.Storage`
      Hold a resource between periods and represent its inlet, outlet,
      and inventory capacity.

   :class:`~energia.components.operations.transport.Transport` and :class:`~energia.components.spatial.linkage.Linkage`
      Describe transport operations and the routes connecting locations.

Account for costs and impacts
-----------------------------

.. container:: energia-reference-list

   :class:`~energia.components.commodities.currency.Currency`
      Represent monetary quantities and their units.

   :class:`~energia.components.commodities.material.Material`
      Describe materials used by a system, including construction requirements.

   :class:`~energia.components.commodities.emission.Emission`
      Account for emissions associated with the system.

Inspect the formulation and results
-----------------------------------

.. container:: energia-reference-list

   :doc:`Modeling <_autosummary/energia.modeling>`
      Follow indices, parameters, variables, and constraints into the
      mathematical representation. The
      :doc:`balance reference <_autosummary/energia.modeling.constraints.balance>`
      describes how resource balances are assembled.

   :doc:`Plotting <_autosummary/energia.plotting>`
      Select and plot model results. For worked figures and export
      examples, see the :doc:`plotting guide <tutorials/plotting/index>`.

Physical units and prices
-------------------------

Use ``energia.units`` for physical conversions. Convert a magnitude with
``convert`` or resolve a numeric multiplier with ``factor`` before building a
solver expression. An absolute Celsius temperature needs an offset.
A difference uses ``delta_degC``.

.. code-block:: python

   from energia.units import K, MW, convert, degC, delta_degC, factor, kW

   assert convert(25, degC, K) == 298.15
   assert factor(delta_degC, K) == 1
   minimum_kw = 0.2 * factor(MW, kW)
   assert minimum_kw == 200

Give solver expressions, bounds and prices bare numbers in the chosen
units. For a capacity expressed in MW, write ``factor(MW, kW) * capacity``.
Multiplying the sample by a unit or quantity raises ``TypeError``.
Convert absolute temperatures before building the expression.

Use ``tonne`` for 1,000 kg and ``short_ton`` for 907.18474 kg.
For model-local units, ``source.howmany(target)`` and ``source / target``
both count target units per source. Creating a derived unit leaves its
parent unchanged. The existing ``model.ton`` still means a metric tonne.
Units with separate roots remain unrelated even if the labels match.

Call ``validate_resource_basis(source, target, conversion=recipe)`` before
applying factors to resource data. A kilogram of water cannot stand in for
a kilogram of hydrogen. A change of resource requires a directed conversion
on the same model and separate application of its yield. Supply density
and interval duration explicitly where required. For labeled arrays install
``energiapy[labeled]``, use unique coordinates, and align series with
``xarray.align(..., join="exact")`` before arithmetic.

Choosing the cost currency
~~~~~~~~~~~~~~~~~~~~~~~~~~

One unit of the source buys the stated number of target units. The example
uses synthetic quotes. Currency equality tests identity. To declare parity
on an unquoted pair, pass ``1.0`` to ``set_rate``.

.. code-block:: python

   from energia import Currency, Model, Resource

   model = Model()
   model.eur, model.usd = Currency(), Currency()
   model.eur.set_rate(model.usd, 0.8)
   assert model.usd.howmany(model.eur) == 1.25
   model.set_default_currency(model.usd)
   model.power = Resource(take=True, price=0.05)

With no currency, an implicit cost creates ``cash``. A single currency
is selected automatically. With several, select a default before defining
``price``, ``capex``, ``opex``, ``invcapex`` or ``inventory_cost``. A new
selection affects future bindings only. You can also bind a charge directly
with ``model.usd.spend(model.power.consume) == price``. Use one binding per
charge. Selecting a currency does not convert a price.

For dated prices, specify reference units per currency for each observed
pair of date and scenario. Divide by the energy conversion factor when
converting a rate per MWh to a rate per kWh.

.. code-block:: python

   from datetime import date
   from energia import ExchangeRates
   from energia.units import MWh, kWh, per_unit_factor

   day = date(2026, 1, 1)
   rates = ExchangeRates(
       model.usd, [model.eur], [(day, "base"), (day, "high")],
       [(day, "base", model.eur, 0.8), (day, "high", model.eur, 0.9)],
   )
   fx = rates.factor(model.eur, model.usd, on=day, scenario="high")
   usd_per_kwh = 50 * per_unit_factor(MWh, kWh, numerator=fx)
   assert usd_per_kwh == 0.045

The high scenario gives 0.045 USD/kWh. A missing observation raises an
error. Static rates and the model scenario remain unchanged.

When migrating, rebuild and solve models that depended on currency order,
scalar expressions on the left of an equality, or repeated constraints at
different locations. Recalculate reports that used the old mass ratios,
implicit parity or indirect exchange rates. See the
:doc:`measurement tutorial <tutorials/defining_components/measurement>`
for a worked electricity bill.

Full module reference
----------------------

Browse the :doc:`Energia module index <_autosummary/energia>` for all
documented modules, classes, and functions.

.. autosummary::
   :toctree: _autosummary
   :recursive:
   :nosignatures:

   energia

Converting bound samples
------------------------

``sample.__gana__()`` selects existing variables for an explicit site or link
and time domain. It leaves the original domain unchanged. Bind the family
first. Unresolved, lagged and nested
selections raise an error. A sample expression returns its existing
algebra. Conversion does not register comparisons. Building the original
expression through sample arithmetic can declare variables.

Gana 2.3.0 provides ``as_gana(sample)`` for both selected variables and
scaled expressions. Use ``validate_same_program`` before combining handles
from different inputs. On Gana 1.9.0, 2.1.0 and 2.2.0, pass the native
variable from an already bound sample explicitly and apply the scale
to that variable. Calling ``sample.V()`` on an unbound family can create
a variable.
