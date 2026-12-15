.. _applications:

Built Models
============

.. container:: energia-page-lead

   Start with a working model. Change an input, solve again, and see how
   the decision changes.

Choose a question below. Each notebook introduces its system, inputs,
formulation, and results. For a first model, begin with the
:doc:`wind-and-factory lesson <../../tutorials/getting_started/first_optimization_model>`.

Production and supply chains
----------------------------

Follow material through production stages, carry stock between periods,
and choose routes through a supply network.

.. container:: energia-model-list

   :doc:`Coffee production <coffee>`
      How many fresh cherries do we need to fill each day's orders, and
      how large should the processing equipment be?

   :doc:`Network disruptions <ivanov_network>`
      Can advance production and alternative routes cover a demand surge
      when a direct connection closes?

   :doc:`Daily production budgets and hourly shipments <multiscale_network>`
      Why use the more expensive supplier when the cheaper plant can
      meet every hourly peak?

   :doc:`Two-stage production <renewable_production>`
      When should we make steel and finished goods, and how does solar
      supply change the orders we can fill?

.. toctree::
   :maxdepth: 1
   :hidden:
   :titlesonly:

   Coffee production <coffee>
   Network disruptions <ivanov_network>
   Daily production budgets and hourly shipments <multiscale_network>
   Two-stage production <renewable_production>

Energy system design and emissions
----------------------------------

Choose equipment and operating schedules while accounting for the
resources, materials, and emissions they require.

.. container:: energia-model-list

   :doc:`Houston energy system <houston_design>`
      What generation, storage, and hydrogen equipment should we install
      to meet electricity and compressed-hydrogen demand?

   :doc:`Capacity expansion and retirement <capacity_expansion>`
      Should we build for a future peak now, or add and retire capacity
      as demand changes?

   :doc:`Dispatch with ramp limits <flexible_dispatch>`
      When do limits on changing thermal output make backup electricity
      necessary?

   :doc:`Storage and terminal reserve <storage_chronology>`
      When should a battery charge, and how does a required final reserve
      change its schedule?

   :doc:`Electricity, heat and cooling <industrial_energy_hub>`
      When is combined heat and power useful if we can also buy grid
      electricity and run separate boilers and chillers?

   :doc:`Solar and wind under policy limits <sustainable_design>`
      How do land, employment, and embodied-emissions limits change the
      mix of solar and wind capacity?

   :doc:`Multi-location hydrogen supply <multilocation_hydrogen>`
      Should we supply New York by shipping hydrogen from Houston and
      San Diego, transmitting electricity, or using both routes?

   :doc:`Hydrogen pathways <hydrogen_pathways>`
      How do future demand and carbon-capture credits change investment
      in electrolysis and reforming?

   :doc:`Materials and emissions budgets <materials_and_emissions>`
      Does a tighter embodied-emissions budget change the size of a
      solar-and-battery system, its construction materials, or both?

   :doc:`Hydrogen supply and shortages <hydrogen_flexibility>`
      Can a higher shortage penalty eliminate unmet hydrogen demand
      under a carbon cap?

.. toctree::
   :maxdepth: 1
   :hidden:
   :titlesonly:

   Houston energy system <houston_design>
   Capacity expansion and retirement <capacity_expansion>
   Dispatch with ramp limits <flexible_dispatch>
   Storage and terminal reserve <storage_chronology>
   Electricity, heat and cooling <industrial_energy_hub>
   Solar and wind under policy limits <sustainable_design>
   Multi-location hydrogen supply <multilocation_hydrogen>
   Hydrogen pathways <hydrogen_pathways>
   Materials and emissions budgets <materials_and_emissions>
   Hydrogen supply and shortages <hydrogen_flexibility>

Uncertainty and time series
---------------------------

Let a requirement vary, choose a service target, or compare a reduced
time series with the observations it represents.

.. container:: energia-model-list

   :doc:`Multiparametric hydrogen production <parametric_hydrogen>`
      Which dispatch rules apply as hydrogen demand and available water
      change, and where does the system become infeasible?

   :doc:`Chance-constrained demand <chance_constrained_demand>`
      How much supply should we schedule to meet a chosen probability
      of covering demand in each time block?

   :doc:`Aligning load and solar profiles <warped_profiles>`
      How does grouping observations with dynamic time warping change
      estimated grid purchases and peak demand?

.. toctree::
   :maxdepth: 1
   :hidden:
   :titlesonly:

   Multiparametric hydrogen production <parametric_hydrogen>
   Chance-constrained demand <chance_constrained_demand>
   Aligning load and solar profiles <warped_profiles>

.. container:: energia-page-next

   For deterministic models, ``Model.opt()`` uses HiGHS by default.
   The multiparametric hydrogen notebook describes its PPOPT and Gurobi
   setup. Follow each notebook's running instructions for its data and
   solver requirements.

   Looking for the implementation of a paper? Browse the
   :doc:`Case Studies <studies_from_papers>`.
