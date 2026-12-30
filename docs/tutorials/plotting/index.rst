Plotting
========

.. container:: energia-page-lead

   Select the inputs and results that answer your question, then compose
   and export the figure.

How much of the available wind power did we use? Start with the quarterly
schedule to compare availability with the solved operation. Once you
have a plot, combine it with others and export it at the size you need.

.. container:: energia-reference-list

   :doc:`Plotting scenarios and solutions <../additional_features/plotting>`
      Follow a wind-farm example from input bounds to the solved schedule
      and its operating cost.

   :doc:`Manuscript plots <../additional_features/manuscript_plotting>`
      Choose a chart, arrange panels, preserve units and time coordinates,
      and export PDF, SVG, or PNG figures.

Compare dispatch at two gas prices
----------------------------------

The :doc:`industrial energy hub <../../examples/case_studies/industrial_energy_hub>`
supplies electricity, heat and cooling over four hours. At 90 currency
units per MWh, the grid supplies 4.667 MWh in hour 1. Users consume
4 MWh and the electric chiller consumes the remaining 0.667 MWh.

With a Gana build that provides ``gana.plotting.interactive``, run the
following command from the Energia checkout to inspect the saved cases.
The command checks the archived data and requires no solver run.

.. code-block:: console

   python tools/industrial_dispatch.py dispatch.html

Select an hour to inspect all three services. Pin either gas price as
the reference. The table reports each supply contribution in MWh and
the change relative to the reference. The cost above each figure covers
the complete schedule.

For a fresh comparison after running the notebook from the repository
root, use the two solved models directly.

.. code-block:: python

   from gana.plotting import interactive
   from tools.industrial_dispatch import from_model

   view = interactive(
       {"25 CU/MWh": from_model(low_gas), "90 CU/MWh": from_model(high_gas)},
       selector="Gas price",
       compare=True,
   )
   view

Each model has its own solution zero. The example identifies CHP heat
and electricity separately and maps periods 0–3 to hours 1–4. Earlier
Gana builds, including 2.2.0, support the static plots. The interactive
exporter is optional.

.. toctree::
   :maxdepth: 1
   :hidden:
   :titlesonly:

   Plotting Scenarios and Solutions <../additional_features/plotting>
   Manuscript plots <../additional_features/manuscript_plotting>

.. container:: energia-page-next

   Looking for a plotting method or result-selection function? Open the
   :doc:`plotting API <../../_autosummary/energia.plotting>`.
