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

.. _industrial-comparison:

Compare dispatch at two gas prices
----------------------------------

The :doc:`industrial energy hub <../../examples/case_studies/industrial_energy_hub>`
supplies electricity, heat and cooling over four hours. At 90 currency
units per MWh, the grid supplies 4.667 MWh in hour 1. Users consume
4 MWh and the electric chiller consumes the remaining 0.667 MWh.

Select **hour 2**. The electricity bar reaches 7 MWh. The combined
heat and power unit supplies 4.444 MWh and the grid supplies the
remaining 2.556 MWh. Follow the same hour down to the cooling panel.
The electric chiller uses 1 MWh of the electricity to supply 3 MWh
of cooling.

.. container:: plot-example

   .. raw:: html

      <p><a href="../../_static/plots/dispatch.html">Open the comparison on its own</a></p>
      <iframe title="Hourly electricity, heat and cooling at two gas prices"
              src="../../_static/plots/dispatch.html" sandbox="allow-scripts"></iframe>

   .. image:: ../../_static/frontpage/industrial_dispatch.png
      :alt: Gas at 90 CU/MWh shifts cooling to the electric chiller and increases grid purchases.
      :class: plot-still
      :width: 100%

Pin either gas price as the reference. The table reports the selected
value minus the reference value for each supply and load in MWh.
**Swap reference** reverses the sign. The costs above the figures
cover all four hours and rise from 1,339.934 to 3,926.667 currency
units (CU) as gas becomes more expensive.

Recreate the comparison
~~~~~~~~~~~~~~~~~~~~~~~

The embedded example uses verified, archived results. To save your own
copy, run the following command from the Energia checkout with a Gana
build that provides ``gana.plotting.interactive``. No solver run is needed.

.. code-block:: console

   python tools/industrial_dispatch.py dispatch.html

The industrial notebook builds its own view from the solved schedules.
To use the two models directly from the repository root after running
the notebook, import the example's adapter.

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
