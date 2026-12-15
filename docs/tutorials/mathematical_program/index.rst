Mathematical Program
====================

Selecting a deterministic solver
--------------------------------

Suppose we need two hours of labor and pay 3 USD per hour. We can
purchase as many hours as we like, but must supply exactly two.

.. code-block:: python

   from energia import Model, Resource

   model = Model()
   model.labor = Resource(take=True, price=3)
   model.labor.release == 2

We want to minimize expenditure. Setting the objective and solving
are two separate steps.

.. code-block:: python

   model.cash.spend.obj()
   model.opt()
   print(model.program.active_objective.X)

The minimum expenditure is 6 USD. Energia uses HiGHS by default for
linear and mixed-integer models. With a fresh model we could set the
objective and solve in one call with ``model.cash.spend.opt()``.
Pass ``using="gurobi"`` to either form of ``opt()`` to use Gurobi.
Use ``model.solve()`` for multiparametric problems.

To keep the solution for later, save it in a directory where you can
write files.

.. code-block:: python

   model.save(as_type="json", path="result.json")

.. toctree::
   :maxdepth: 1
   :hidden:

   formulation
   the_program
   special_constraints
