.. _interactive-examples:
.. _case-studies:

Case Studies
============

Suppose we know the size of a wind farm. How much power can we supply
in each quarter? Start with :doc:`Scheduling <../scheduling>` to see how
availability and demand enter the model. Now suppose we can choose what
to build. In :doc:`Multiscale MILP <../design_scheduling>` we can also
install solar panels and store electricity for later use. In the
:doc:`Houston application <houston_design>`, we have to supply both
electricity and hydrogen.

You can run each notebook independently. Choose an example by the question
you want to answer.

.. toctree::
   :maxdepth: 1
   :hidden:
   :titlesonly:

   ../modeling_examples
   applications
   studies_from_papers

:doc:`../modeling_examples`
   How do we write a balance, represent a choice of technology, or account
   for a period that occurs more than once?

.. _supply-chains-and-energy-system-design:
.. _uncertainty-and-profile-reduction:

:doc:`applications`
   How should we schedule two stages of production? Where should we
   produce hydrogen, and how should we deliver it?

.. _hydrogen-case-studies:
.. _energy-materials-and-mobility:

:doc:`studies_from_papers`
   How does counting construction emissions change the design of a
   hydrogen supply system? How does a change in the vehicle fleet affect the
   materials and energy we need?

.. dropdown:: Find a plot by notebook

   .. list-table:: Result plots
      :header-rows: 1
      :widths: 35 65

      * - Example
        - View
      * - :doc:`Material and operating modes <../material_process_modes>`
        - Construction choices, electricity output, electrolyzer demand and price bands
      * - :doc:`Seattle to Topeka <../seattle_topeka>`
        - Cases shipped, available supply, market orders and freight by route
      * - :doc:`Weighted representative periods <../temporal_clustering>`
        - Hourly profiles, grid purchases and the cost of using representative hours
      * - :doc:`Weather to dispatch <../weather_to_dispatch>`
        - Hourly availability, solar and wind generation, grid purchases and demand
      * - :doc:`coffee`
        - Daily cherry purchases and brewed coffee deliveries in tonnes
      * - :doc:`ivanov_network`
        - Disruption cost, emergency supply and arrivals by route
      * - :doc:`multiscale_network`
        - Hourly hydrogen receipts and two-hour production totals against A’s budget
      * - :doc:`houston_design`
        - Installed capacities, power and hydrogen delivery, and battery inventory
      * - :doc:`capacity_expansion`
        - Annual capacity, additions, retirements and cost components
      * - :doc:`flexible_dispatch`
        - Thermal and backup supply, hourly changes and ramp limits
      * - :doc:`storage_chronology`
        - Prices, purchases, battery operation and end-of-hour inventory
      * - :doc:`industrial_energy_hub`
        - Hourly electricity, heat and cooling, energy purchases, cost and gas emissions
      * - :doc:`sustainable_design`
        - Solar and wind capacity, cost, land, employment and emissions under policy limits
      * - :doc:`multilocation_hydrogen`
        - Hydrogen and electricity shipments by origin for rail and grid service
      * - :doc:`hydrogen_pathways`
        - Capacity additions, installed capacity, planning cost and vented carbon dioxide
      * - :doc:`materials_and_emissions`
        - PV capacity, battery space, cost and embodied emissions for three designs
      * - :doc:`time_varying_emissions`
        - Hourly grid factors, hydrogen deliveries and costs of daily emissions reductions
      * - :doc:`scope_three_emissions`
        - Plant capacities, hourly hydrogen supply, construction emissions and annual costs
      * - :doc:`materials_mobility_nexus`
        - Vehicle materials, electricity schedules and Texas mobility
      * - :doc:`renewable_production`
        - Stage production, sales, unmet demand, inventories and grid purchases
      * - :doc:`parametric_hydrogen`
        - Dispatch regions and generation for two combinations of demand and available water
      * - :doc:`chance_constrained_demand`
        - Demand intervals, service thresholds, daily cost and installed capacity
      * - :doc:`hydrogen_flexibility`
        - Supply cost, unmet hydrogen and the two production routes by block
      * - :doc:`warped_profiles`
        - Two-hour counts, aligned profiles, daily grid energy and peak purchases

For help selecting a result or exporting a figure, see
:doc:`../../tutorials/plotting/index`.
