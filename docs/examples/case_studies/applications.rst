.. _applications:

Built Models
============

These notebooks use compact models to explore an engineering decision.
For deterministic models, ``Model.opt()`` uses HiGHS by default. The
multiparametric hydrogen example uses ``Model.solve()`` with PPOPT.

Production and supply chains
----------------------------

How many tonnes of coffee cherries should we buy each day? In the two-stage
production example, we can also carry inventory from one month to the
next. In a supply network, we have to decide which routes to use when
a connection is disrupted.

.. toctree::
   :maxdepth: 1
   :titlesonly:

   Coffee production <coffee>
   Network disruptions <ivanov_network>
   Daily production budgets and hourly shipments <multiscale_network>
   Two-stage production <renewable_production>

Energy system design and emissions
----------------------------------

Should we move hydrogen by rail or transmit electricity directly?
Compare the two options in the multi-location example. The other
designs let us ask how storage, capture credits, construction materials
and a limit on emissions affect our choices.

.. toctree::
   :maxdepth: 1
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

We can let demand vary over a specified range or ask how much capacity
we need to meet a service probability. When we work with a shorter
profile, we also need to know how many observations each block represents.

.. toctree::
   :maxdepth: 1
   :titlesonly:

   Multiparametric hydrogen production <parametric_hydrogen>
   Chance-constrained demand <chance_constrained_demand>
   Aligning load and solar profiles <warped_profiles>
