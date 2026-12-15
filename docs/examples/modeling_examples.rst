Modeling examples
=================

In the scheduling example we know the capacity of the wind farm.
What changes in the formulation when we have to decide how much
capacity to install? Follow the multiscale examples to see how we
make that choice and account for the materials used in construction.

.. toctree::
   :maxdepth: 1
   :titlesonly:

   Supply and uncertain prices <tiny>
   Scheduling <scheduling>
   Multiscale MILP <design_scheduling>
   Multiscale MILP using attributes <design_scheduling_attrs>
   Materials and emissions <design_scheduling_material>
   Material and operating modes <material_process_modes>
   Seattle to Topeka <seattle_topeka>
   Weighted representative periods <temporal_clustering>
   Weather to dispatch <weather_to_dispatch>
   Custom scores and solution recovery <solution_workflow>

For a spatial model, try :doc:`Seattle to Topeka <seattle_topeka>`.
There we have to decide how much to ship along each route. For a
different way of representing time, see how an
:doc:`occurrence weight <temporal_clustering>` changes the contribution
of a representative period to a total.
