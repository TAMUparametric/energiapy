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

Full module reference
----------------------

Browse the :doc:`Energia module index <_autosummary/energia>` for all
documented modules, classes, and functions.

.. autosummary::
   :toctree: _autosummary
   :recursive:
   :nosignatures:

   energia
