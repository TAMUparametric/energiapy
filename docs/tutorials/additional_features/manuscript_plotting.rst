Manuscript plots
================

The figure in :doc:`plotting` answers two questions about the same schedule.
How much electricity did we deliver each quarter? What did it cost us?
We can use the same plot description for the notebook and the manuscript.
Only the size and typography need to change.

Construction and composition
----------------------------

Here is the complete example. We use the bundled four-quarter wind farm
and take each unit of electricity to be 1 MWh. The cost is in USD. The
default solver is HiGHS.

.. code-block:: python

   from energia import Unit
   from energia.library.examples.energy import scheduling
   from gana.plotting import grid

   m = scheduling()
   m.power.basis = Unit(label="MWh")
   m.usd.basis = Unit(label="USD")
   m.usd.spend.opt()

   wind = m.wf.operate(m.q)
   cost = m.usd.spend(m.q, m.wf.operate)
   operation = m.bar(wind, n_sol=0, label="Operation")
   delivery = m.release.scatter(label="Delivery")
   electricity = (operation + delivery).with_options(
       xlabel="", ylabel="Electricity (MWh)"
   )
   expenditure = cost.bar(
       xlabel="Quarter", ylabel="Operating cost (USD)", legend=False
   )
   schedule = grid(
       [electricity], [expenditure], sharex=True,
       ticks=range(4), tick_labels=["Q1", "Q2", "Q3", "Q4"],
       fig_size=(6.4, 5.0),
   )

Energia selects the physical quantities. Gana gives us a description of
the figure, including its data. Choose the next step according to what
you need.

.. list-table::
   :header-rows: 1
   :widths: 37 63

   * - Call
     - Result
   * - ``view = schedule.display()``
     - Displays the figure and returns the rendered result.
   * - ``view = schedule.render()``
     - Creates the figure for inspection. Read ``view.figure``, ``view.axes``
       and ``view.data`` for the Matplotlib figure, its axes and the plotted
       series.
   * - ``schedule.save("wind-schedule.pdf")``
     - Renders to a file, closes the figure it created and returns the path.
       No prior call to ``display()`` or ``render()`` is necessary.

A model can collect several samples in one call. For example,
``m.bar(wind, m.power.release(m.q))`` groups two bars at each quarter.
The same grouping results from ``wind.bar() + m.power.release(m.q).bar()``.
Above, we use ``+`` to put a delivery marker on each operating bar.
Both describe the same electricity, so stacking them would count it twice.

Each argument to ``grid`` supplies a row. Use ``grid([a, b])`` to put two
plots side by side and ``grid([a], [b])`` to put one above the other. We share the quarter axis and give expenditure its own vertical
scale. A common unit alone does not justify a shared axis. For instance,
an inventory in MWh is a stock, whereas the MWh generated during a quarter
measure activity over that quarter.

Publication export
------------------

Choose the physical size in inches. A width of 3.5 inches can suit a
single column and 7.2 inches a full page. Check the journal's dimensions
before choosing a size. Gana's default theme supplies the fonts, line
styles, patterned fills and legend. The print profile adjusts the
typography and strokes for the smaller figure. Gana restores the
caller's Matplotlib settings after export.

.. code-block:: python

   schedule.save("wind-schedule.pdf", profile="print", fig_size=(3.5, 4.5))
   schedule.save("wind-schedule.svg", profile="print", fig_size=(3.5, 4.5))

.. figure:: ../../_static/plotting-tutorial/wind-schedule.svg
   :width: 336px
   :alt: Quarterly electricity supplied and delivered, with operating cost on a separate panel. Both are highest in Q3.

   In Q3, the farm supplies all 100 MWh available and spends USD 430,000.
   The marker on each bar shows that delivery equals generation.

Download the :download:`PDF <../../_static/plotting-tutorial/wind-schedule.pdf>`
or :download:`SVG <../../_static/plotting-tutorial/wind-schedule.svg>`
to inspect the figure at its final size.

* **PDF.** The example embeds Latin Modern outlines as Type 3 fonts. If
  the journal requires Type 1 or TrueType text, choose a compatible font
  or TeX setup and inspect the exported file. Changing ``pdf.fonttype``
  alone cannot convert an OpenType/CFF font to TrueType.
* **SVG.** The default preserves the glyphs as paths. To keep the text
  editable, pass ``rc={"svg.fonttype": "none"}`` to ``save()`` and install
  the matching font wherever you edit the figure.
* **PNG.** Use a ``.png`` filename and specify the raster resolution with
  ``dpi``. At 300 dpi the size above gives 1,050 by 1,350 pixels.

Choosing a chart
----------------

Samples, aspects and models offer the same seven plotting methods.
In a notebook, end the cell with ``wind.line()`` to display the profile.
Use ``schedule.display()`` for an explicit preview. Mathematical ``show()``
continues to display the formulation.

After a multiparametric solve, ``m.solution`` follows the active program.
Use ``m.solution.at(*theta)`` to inspect a point without recording it.
``m.eval(*theta)`` records rounded values. For the two parameters in
:doc:`../../examples/case_studies/parametric_hydrogen`, mark the two
dispatches directly on the patterned map.

.. code-block:: python

   fig = m.solution.plot(
       points=[(0.75, 9), (2, 22)],
       xlabel="Hydrogen requested (t)",
       ylabel="Water available (t)",
   )
   fig.save("regions.pdf")

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - Method
     - Use
   * - ``line``
     - Follow a profile. Use ``marker="o"`` to identify the observations
       or ``step="mid"`` for a step profile.
   * - ``scatter``
     - Display observations. Supply ``x=other_sample`` to compare two
       quantities at matching coordinates.
   * - ``bar``
     - Compare discrete periods or group several series side by side.
   * - ``stacked``
     - Add compatible contributions within a period. This is equivalent
       to ``bar(kind="stacked")``.
   * - ``area``
     - Fill the area under a profile. Use ``kind="stacked"`` for additive
       contributions.
   * - ``band``
     - Show an interval using explicit ``lower`` and ``upper`` arrays or
       samples that each select one series.
   * - ``errorbar``
     - Supply deviations with ``xerr`` or ``yerr``. Neither this method
       nor ``band`` estimates uncertainty.

Time and physical meaning
-------------------------

**Scenario or solution?** For declared inputs, look up a parameter in
``m.scenario`` as in :doc:`plotting`. The keys ``ub``, ``lb`` and ``eq``
identify upper, lower and fixed bounds. For a calculation, the source
aspect and component precede ``calc``. Use Gana's public chart functions
with the input values. Check the units and period order before assigning
a common axis to arrays.

For results, select a single registered domain. Here ``m.release`` has
only one, so the aspect alone suffices. Operation has both quarterly
and annual values. Specify ``m.wf.operate(m.q)`` for the quarters.
When necessary, give the location and related activity explicitly.
An ambiguous or unknown selection raises an error without declaring
new variables.

**Which solve?** The default ``n_sol=0`` selects the first stored
solution. After a second successful solve, ``n_sol=1`` selects the
second. An unavailable solution raises an error. An existing plot
keeps the values captured when you constructed it.

**Which periods?** To inspect a selection without rendering a figure,
ask for its Gana series.

.. code-block:: python

   from energia.plotting import records

   (selected,) = records(m.wf.operate(m.q[1::2]), n_sol=0)
   print(selected.x, selected.values, selected.unit)

The result is ``(1, 3) (70.0, 30.0) MWh``. Each record retains the source,
coordinates, solution number, label and declared unit. The complete time
tuple determines each position, even across several containing periods.
Other varying coordinates, such as modes, give distinct series. Two lines
may use different slices of the same time scale. Grouped and stacked
contributions must have the same coordinates in the same order.

**What does a value measure?** Plots use stored values. They preserve
missing observations and leave representative periods in their modeled
order. To report a weighted total or convert a rate to energy, select a
quantity that includes the required weights or durations. Changing
``ylabel`` changes the text only. If no basis was declared, the unit remains
unspecified.

A figure with several time scales
---------------------------------

.. image:: ../../_static/energia-plotting-gallery.png
   :alt: Generation, installed capacity, storage inventory and operating expenditure in the bundled design and scheduling model.

In the bundled design and scheduling example, solar capacity is 100 model
units even though solar operation falls to zero in the last period.
The left panels show individual periods. The right panels show installed
capacity and operating expenditure over the planning horizon.

From the repository root, reproduce the gallery, individual PDF, SVG and
300 dpi PNG figures and the plotted values with the following command.

.. code-block:: bash

   python tools/plotting_gallery.py energia-figures
